using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.Models;
using Papyon.ViewModels;
namespace Papyon.Controllers;

[Authorize(Roles = "Manager")]
public class ApartmentsController(PapyonDbContext db) : PapyonController(db)
{
    public async Task<IActionResult> Index()
    {
        var apartments = await Db.Apartments.AsNoTracking().OrderBy(a => a.Id).ToListAsync();
        return View(apartments);
    }
    [HttpGet]
    public async Task<IActionResult> Edit(int? id)
    {
        if (id == null)
        {
            return View(new ApartmentForm());
        }

        var item = await Db.Apartments.FindAsync(id);
        if (item == null)
        {
            return NotFound();
        }
        return View(new ApartmentForm
        {
            Id = item.Id,
            Number = item.Number,
            Floor = item.Floor,
            OwnerName = item.OwnerName
        });
    }
    [HttpPost]
    public async Task<IActionResult> Edit(ApartmentForm form)
    {
        if (!ModelState.IsValid)
        {
            return View(form);
        }

        var item = form.Id == 0 ? new Apartment() : await Db.Apartments.FindAsync(form.Id);
        if (item == null)
        {
            return NotFound();
        }

        item.Number = form.Number.Trim();
        item.Floor = form.Floor;
        item.OwnerName = form.OwnerName.Trim();
        if (form.Id == 0)
        {
            Db.Apartments.Add(item);
        }

        try
        {
            await Db.SaveChangesAsync();
        }
        catch (DbUpdateException)
        {
            ModelState.AddModelError("", "Bu daire numarası zaten kullanılıyor.");
            return View(form);
        }
        TempData["Success"] = "Daire kaydedildi.";
        return RedirectToAction(nameof(Index));
    }
    [HttpPost]
    public async Task<IActionResult> Delete(int id)
    {
        var item = await Db.Apartments.FindAsync(id);
        if (item == null)
        {
            return NotFound();
        }

        if (await Db.AppUsers.AnyAsync(u => u.ApartmentId == id) || await Db.Charges.AnyAsync(c => c.ApartmentId == id))
        {
            TempData["Error"] = "Sakini veya aidat geçmişi olan daire silinemez.";
        }
        else
        {
            Db.Apartments.Remove(item);
            try
            {
                await Db.SaveChangesAsync();
                TempData["Success"] = "Daire silindi.";
            }
            catch (DbUpdateException)
            {
                TempData["Error"] = "Daireye bağlı kayıtlar var; silinemedi.";
            }
        }
        return RedirectToAction(nameof(Index));
    }
}
