using System.Security.Claims;
using Microsoft.AspNetCore.Mvc;
using Papyon.Data;
using Papyon.Models;
namespace Papyon.Controllers;

public abstract class PapyonController(PapyonDbContext db) : Controller
{
    protected readonly PapyonDbContext Db = db;
    protected int CurrentUserId => int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
    protected bool IsManager => User.IsInRole("Manager");
    // Sahiplik sunucuda kontrol edilir; URL'deki id değiştirilse de başka daire görünmez.
    protected IQueryable<Charge> AccessibleCharges() => IsManager ? Db.Charges :
        Db.Charges.Where(c => Db.AppUsers.Any(u => u.Id == CurrentUserId && u.ApartmentId == c.ApartmentId));
}
