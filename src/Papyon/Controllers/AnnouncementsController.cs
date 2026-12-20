using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.Models;
using Papyon.ViewModels;
namespace Papyon.Controllers;

public class AnnouncementsController(PapyonDbContext db) : PapyonController(db)
{
    public async Task<IActionResult> Index() => View(await Db.Announcements.AsNoTracking().OrderByDescending(a => a.PublishedAt).ToListAsync());
    [Authorize(Roles = "Manager"), HttpGet]
    public async Task<IActionResult> Edit(int? id)
    {
        if (id == null)
        {
            return View(new AnnouncementForm());
        }

        var item = await Db.Announcements.FindAsync(id);
        return item == null ? NotFound() : View(new AnnouncementForm { Id = item.Id, Title = item.Title, Body = item.Body });
    }
    [Authorize(Roles = "Manager"), HttpPost]
    public async Task<IActionResult> Edit(AnnouncementForm form)
    {
        if (!ModelState.IsValid)
        {
            return View(form);
        }

        var item = form.Id == 0 ? new Announcement { AuthorId = CurrentUserId, PublishedAt = DateTime.UtcNow } : await Db.Announcements.FindAsync(form.Id);
        if (item == null)
        {
            return NotFound();
        }

        item.Title = form.Title.Trim();
        item.Body = form.Body.Trim();
        if (form.Id == 0)
        {
            Db.Announcements.Add(item);
        }

        await Db.SaveChangesAsync();
        TempData["Success"] = "Duyuru kaydedildi.";
        return RedirectToAction(nameof(Index));
    }
    [Authorize(Roles = "Manager"), HttpPost]
    public async Task<IActionResult> Delete(int id)
    {
        var item = await Db.Announcements.FindAsync(id);
        if (item == null)
        {
            return NotFound();
        }

        Db.Announcements.Remove(item);
        await Db.SaveChangesAsync();
        TempData["Success"] = "Duyuru silindi.";
        return RedirectToAction(nameof(Index));
    }
}
