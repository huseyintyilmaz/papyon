using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.ViewModels;
namespace Papyon.Controllers;

[Authorize(Roles = "Manager")]
public class ResidentsController(PapyonDbContext db) : PapyonController(db)
{
    public async Task<IActionResult> Index() => View(await Db.AppUsers.AsNoTracking().Include(u => u.Apartment).Where(u => u.Role == "Resident").OrderBy(u => u.FullName).ToListAsync());
    private async Task Choices() => ViewBag.Apartments = new SelectList(await Db.Apartments.OrderBy(a => a.Id).ToListAsync(), "Id", "Number");
    [HttpGet]
    public async Task<IActionResult> Edit(int id)
    {
        var user = await Db.AppUsers.SingleOrDefaultAsync(u => u.Id == id && u.Role == "Resident");
        if (user == null)
        {
            return NotFound();
        }

        await Choices();
        return View(new ResidentForm { Id = user.Id, FullName = user.FullName, ApartmentId = user.ApartmentId });
    }
    [HttpPost]
    public async Task<IActionResult> Edit(ResidentForm form)
    {
        var user = await Db.AppUsers.SingleOrDefaultAsync(u => u.Id == form.Id && u.Role == "Resident");
        if (user == null)
        {
            return NotFound();
        }

        form.FullName = user.FullName;
        if (form.ApartmentId != null && !await Db.Apartments.AnyAsync(a => a.Id == form.ApartmentId))
        {
            ModelState.AddModelError(nameof(form.ApartmentId), "Daire bulunamadı.");
        }

        if (!ModelState.IsValid)
        {
            await Choices();
            return View(form);
        }
        user.ApartmentId = form.ApartmentId;
        await Db.SaveChangesAsync();
        TempData["Success"] = "Sakinin daire ataması güncellendi.";
        return RedirectToAction(nameof(Index));
    }
}
