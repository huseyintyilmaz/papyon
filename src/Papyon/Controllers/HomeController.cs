using System.Diagnostics;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.Models;
using Papyon.ViewModels;
namespace Papyon.Controllers;

public class HomeController(PapyonDbContext db) : PapyonController(db)
{
    public async Task<IActionResult> Index()
    {
        var charges = await AccessibleCharges().Select(c => new { c.Amount, Paid = c.Payments.Sum(p => (decimal?)p.Amount) ?? 0 }).ToListAsync();
        var announcements = await Db.Announcements.AsNoTracking().OrderByDescending(a => a.PublishedAt).Take(3).ToListAsync();
        var hasApartment = IsManager || await Db.AppUsers.AnyAsync(u => u.Id == CurrentUserId && u.ApartmentId != null);
        return View(new DashboardPage(IsManager ? await Db.Apartments.CountAsync() : 0,
            IsManager ? await Db.AppUsers.CountAsync(u => u.Role == "Resident") : 0,
            charges.Sum(c => c.Amount), charges.Sum(c => c.Paid), announcements, hasApartment));
    }
    [AllowAnonymous, ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
    public IActionResult Error()
    {
        Response.StatusCode = 500;
        return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
    }
}
