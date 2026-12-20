using System.Data;
using System.Globalization;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;
using Npgsql;
using Papyon.Data;
using Papyon.Models;
using Papyon.ViewModels;
namespace Papyon.Controllers;

public class ChargesController(PapyonDbContext db) : PapyonController(db)
{
    // Npgsql, eşzamanlı işlem hatasını başka bir exception içine sarabilir.
    private static bool IsDatabaseWriteError(Exception error)
    {
        return error is DbUpdateException || error is PostgresException { SqlState: "40001" }
            || (error.InnerException != null && IsDatabaseWriteError(error.InnerException));
    }

    private IQueryable<ChargeRow> Rows(IQueryable<Charge> query)
    {
        return query.AsNoTracking()
            .OrderByDescending(c => c.Period)
            .ThenBy(c => c.ApartmentId)
            .Select(c => new ChargeRow(c.Id, c.Apartment.Number, c.Period, c.DueDate, c.Amount,
                c.Payments.Sum(p => (decimal?)p.Amount) ?? 0, c.Description));
    }
    [HttpGet]
    public async Task<IActionResult> Index(string? period, string? status)
    {
        var query = AccessibleCharges();
        if (!string.IsNullOrWhiteSpace(period))
        {
            if (!DateOnly.TryParseExact(period + "-01", "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var month))
            {
                return BadRequest("Geçersiz dönem.");
            }

            query = query.Where(c => c.Period == month);
        }
        var rows = await Rows(query).ToListAsync();
        rows = status switch
        {
            "paid" => rows.Where(c => c.Balance == 0).ToList(),
            "pending" => rows.Where(c => c.Balance > 0).ToList(),
            "partial" => rows.Where(c => c.Paid > 0 && c.Balance > 0).ToList(),
            _ => rows
        };
        // AJAX aynı yetki filtresinden geçer; yalnız tablo HTML'i döner.
        if (Request.Headers["X-Requested-With"] == "XMLHttpRequest")
        {
            return PartialView("_Rows", rows);
        }

        var hasApartment = IsManager || await Db.AppUsers.AnyAsync(u => u.Id == CurrentUserId && u.ApartmentId != null);
        return View(new ChargesPage(period, status, rows, hasApartment));
    }
    [HttpGet]
    public async Task<IActionResult> Details(int id)
    {
        var row = await Rows(AccessibleCharges().Where(c => c.Id == id)).SingleOrDefaultAsync();
        if (row == null)
        {
            return NotFound();
        }

        var payments = await Db.Payments.AsNoTracking()
            .Include(p => p.RecordedBy)
            .Where(p => p.ChargeId == id)
            .OrderByDescending(p => p.PaidOn)
            .ToListAsync();
        return View(new ChargeDetailPage(row, payments));
    }
    private async Task Choices()
    {
        var apartments = await Db.Apartments.OrderBy(a => a.Id).ToListAsync();
        ViewBag.Apartments = new SelectList(apartments, "Id", "Number");
    }
    [Authorize(Roles = "Manager"), HttpGet]
    public async Task<IActionResult> Edit(int? id)
    {
        await Choices();
        if (id == null)
        {
            return View(new ChargeForm());
        }

        var item = await Db.Charges.FindAsync(id);
        if (item == null)
        {
            return NotFound();
        }

        if (await Db.Payments.AnyAsync(p => p.ChargeId == id))
        {
            TempData["Error"] = "Ödeme geçmişi olan aidat değiştirilemez.";
            return RedirectToAction(nameof(Details), new
            {
                id
            });
        }
        return View(new ChargeForm
        {
            Id = item.Id,
            ApartmentId = item.ApartmentId,
            Period = item.Period.ToString("yyyy-MM"),
            Amount = item.Amount,
            DueDate = item.DueDate,
            Description = item.Description
        });
    }
    [Authorize(Roles = "Manager"), HttpPost]
    public async Task<IActionResult> Edit(ChargeForm form)
    {
        if (!DateOnly.TryParseExact(form.Period + "-01", "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var month))
        {
            ModelState.AddModelError(nameof(form.Period), "Geçersiz dönem.");
        }

        if (!await Db.Apartments.AnyAsync(a => a.Id == form.ApartmentId))
        {
            ModelState.AddModelError(nameof(form.ApartmentId), "Daire bulunamadı.");
        }

        if (form.DueDate == default)
        {
            ModelState.AddModelError(nameof(form.DueDate), "Son ödeme tarihi gereklidir.");
        }

        if (!ModelState.IsValid)
        {
            await Choices();
            return View(form);
        }
        await using var tx = await Db.Database.BeginTransactionAsync(IsolationLevel.Serializable);
        var item = form.Id == 0 ? new Charge() : await Db.Charges.FindAsync(form.Id);
        if (item == null)
        {
            return NotFound();
        }

        if (form.Id != 0 && await Db.Payments.AnyAsync(p => p.ChargeId == form.Id))
        {
            ModelState.AddModelError("", "Ödeme geçmişi olan aidat değiştirilemez.");
            await Choices();
            return View(form);
        }
        item.ApartmentId = form.ApartmentId;
        item.Period = month;
        item.Amount = form.Amount;
        item.DueDate = form.DueDate;
        item.Description = form.Description.Trim();
        if (form.Id == 0)
        {
            Db.Charges.Add(item);
        }

        try
        {
            await Db.SaveChangesAsync();
            await tx.CommitAsync();
        }
        catch (Exception ex) when (IsDatabaseWriteError(ex))
        {
            // Dispose, açık işlemi geri alır; COMMIT sırasında zaten bitmiş işlemi tekrar geri almaz.
            await tx.DisposeAsync();
            Db.ChangeTracker.Clear();
            ModelState.AddModelError("", "Bu daire ve döneme ait aidat var veya kayıt aynı anda değişti. Kontrol edip yeniden deneyin.");
            await Choices();
            return View(form);
        }
        TempData["Success"] = "Aidat kaydedildi.";
        return RedirectToAction(nameof(Index));
    }
    [Authorize(Roles = "Manager"), HttpPost]
    public async Task<IActionResult> Delete(int id)
    {
        var item = await Db.Charges.FindAsync(id);
        if (item == null)
        {
            return NotFound();
        }

        if (await Db.Payments.AnyAsync(p => p.ChargeId == id))
        {
            TempData["Error"] = "Ödeme geçmişi olan aidat silinemez.";
        }
        else
        {
            Db.Charges.Remove(item);
            try
            {
                await Db.SaveChangesAsync();
                TempData["Success"] = "Aidat silindi.";
            }
            catch (DbUpdateException)
            {
                TempData["Error"] = "Aidata bağlı ödeme var; silinemedi.";
            }
        }
        return RedirectToAction(nameof(Index));
    }
    [Authorize(Roles = "Resident"), HttpGet]
    public async Task<IActionResult> Checkout(int id)
    {
        var charge = await Rows(AccessibleCharges().Where(c => c.Id == id)).SingleOrDefaultAsync();
        if (charge == null)
        {
            return NotFound();
        }

        if (charge.Balance <= 0)
        {
            TempData["Success"] = "Bu aidatın ödemesi tamamlanmış.";
            return RedirectToAction(nameof(Details), new { id });
        }

        ViewBag.Charge = charge;
        return View(new CheckoutForm
        {
            ChargeId = id,
            Amount = charge.Balance,
            RequestId = Guid.NewGuid()
        });
    }

    [Authorize(Roles = "Resident"), HttpPost]
    public async Task<IActionResult> Checkout(CheckoutForm form)
    {
        // Tutar ve sahiplik, tarayıcıdaki özete güvenilmeden DB'den tekrar kontrol edilir.
        await using var tx = await Db.Database.BeginTransactionAsync(IsolationLevel.Serializable);
        var charge = await Rows(AccessibleCharges().Where(c => c.Id == form.ChargeId)).SingleOrDefaultAsync();
        if (charge == null)
        {
            return NotFound();
        }

        ViewBag.Charge = charge;
        if (form.RequestId == Guid.Empty)
        {
            ModelState.AddModelError("", "Ödeme isteği geçersiz. Sayfayı yenileyip tekrar deneyin.");
        }
        else
        {
            var previous = await Db.Payments.AsNoTracking()
                .SingleOrDefaultAsync(p => p.RequestId == form.RequestId);
            if (previous != null)
            {
                if (previous.ChargeId == form.ChargeId && previous.RecordedById == CurrentUserId)
                {
                    TempData["Success"] = "Ödemeniz daha önce alındı; ikinci kez kaydedilmedi.";
                    return RedirectToAction(nameof(Details), new { id = form.ChargeId });
                }

                ModelState.AddModelError("", "Ödeme isteği geçersiz. Sayfayı yenileyip tekrar deneyin.");
            }
        }

        if (charge.Balance <= 0)
        {
            ModelState.AddModelError("", "Bu aidatın borcu bulunmuyor.");
        }
        else if (form.Amount > charge.Balance)
        {
            ModelState.AddModelError(nameof(form.Amount), "Ödeme tutarı kalan borcu aşamaz.");
        }

        if (!ModelState.IsValid)
        {
            return View(form);
        }

        // Yerel ödeme simülasyonu: banka çağrısı olmadan mevcut Payments tablosuna kayıt eklenir.
        // Bakiye, aidat tutarı - Payments toplamı olarak tüm ekranlarda yeniden hesaplanır.
        Db.Payments.Add(new Payment
        {
            ChargeId = form.ChargeId,
            Amount = form.Amount,
            PaidOn = DateOnly.FromDateTime(DateTime.Today),
            Note = "Kart ile ödeme",
            RecordedById = CurrentUserId,
            RequestId = form.RequestId
        });

        try
        {
            await Db.SaveChangesAsync();
            await tx.CommitAsync();
        }
        catch (Exception ex) when (IsDatabaseWriteError(ex))
        {
            await tx.DisposeAsync();
            Db.ChangeTracker.Clear();
            ModelState.AddModelError("", "Borç bilgisi aynı anda değişti. Aidat detayını kontrol edip tekrar deneyin.");
            return View(form);
        }

        TempData["Success"] = "Ödemeniz alındı.";
        return RedirectToAction(nameof(Details), new { id = form.ChargeId });
    }

    [Authorize(Roles = "Manager"), HttpGet]
    public async Task<IActionResult> Pay(int id)
    {
        var charge = await Rows(Db.Charges.Where(c => c.Id == id)).SingleOrDefaultAsync();
        if (charge == null)
        {
            return NotFound();
        }

        if (charge.Balance <= 0)
        {
            TempData["Error"] = "Bu aidatın borcu bulunmuyor.";
            return RedirectToAction(nameof(Details), new
            {
                id
            });
        }
        ViewBag.Charge = charge;
        return View(new PaymentForm { ChargeId = id, Amount = charge.Balance });
    }
    [Authorize(Roles = "Manager"), HttpPost]
    public async Task<IActionResult> Pay(PaymentForm form)
    {
        await using var tx = await Db.Database.BeginTransactionAsync(IsolationLevel.Serializable);
        var charge = await Rows(Db.Charges.Where(c => c.Id == form.ChargeId)).SingleOrDefaultAsync();
        if (charge == null)
        {
            return NotFound();
        }

        ViewBag.Charge = charge;
        if (form.RequestId == Guid.Empty)
        {
            ModelState.AddModelError("", "Geçersiz ödeme isteği. Sayfayı yenileyin.");
        }

        if (await Db.Payments.AnyAsync(p => p.RequestId == form.RequestId))
        {
            TempData["Success"] = "Bu ödeme zaten kaydedilmişti; ikinci kez eklenmedi.";
            return RedirectToAction(nameof(Details), new
            {
                id = form.ChargeId
            });
        }
        if (form.Amount > charge.Balance)
        {
            ModelState.AddModelError(nameof(form.Amount), "Ödeme kalan borcu aşamaz.");
        }

        if (form.PaidOn == default || form.PaidOn > DateOnly.FromDateTime(DateTime.Today))
        {
            ModelState.AddModelError(nameof(form.PaidOn), "Ödeme tarihi bugün veya geçmiş bir gün olmalı.");
        }

        if (!ModelState.IsValid)
        {
            return View(form);
        }

        Db.Payments.Add(new Payment
        {
            ChargeId = form.ChargeId,
            Amount = form.Amount,
            PaidOn = form.PaidOn,
            Note = (form.Note ?? "").Trim(),
            RecordedById = CurrentUserId,
            RequestId = form.RequestId
        });
        try
        {
            await Db.SaveChangesAsync();
            await tx.CommitAsync();
        }
        catch (Exception ex) when (IsDatabaseWriteError(ex))
        {
            await tx.DisposeAsync();
            ModelState.AddModelError("", "Ödeme aynı anda güncellendi veya zaten kaydedildi. Aidat detayını kontrol edip tekrar deneyin.");
            return View(form);
        }
        TempData["Success"] = "Ödeme kaydedildi.";
        return RedirectToAction(nameof(Details), new
        {
            id = form.ChargeId
        });
    }
}
