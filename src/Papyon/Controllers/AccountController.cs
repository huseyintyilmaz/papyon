using System.Security.Claims;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.Models;
using Papyon.ViewModels;
namespace Papyon.Controllers;

public class AccountController(PapyonDbContext db, IPasswordHasher<AppUser> hasher) : Controller
{
    [AllowAnonymous, HttpGet]
    public IActionResult Login(string? returnUrl) => View(new LoginForm { ReturnUrl = returnUrl });
    [AllowAnonymous, HttpPost]
    public async Task<IActionResult> Login(LoginForm form)
    {
        if (!ModelState.IsValid)
        {
            return View(form);
        }

        var email = form.Email.Trim().ToLowerInvariant();
        var user = await db.AppUsers.SingleOrDefaultAsync(u => u.Email == email);
        var result = user == null ? PasswordVerificationResult.Failed : hasher.VerifyHashedPassword(user, user.PasswordHash, form.Password);
        if (user == null || result == PasswordVerificationResult.Failed)
        {
            ModelState.AddModelError("", "E-posta veya parola hatalı.");
            return View(form);
        }
        if (result == PasswordVerificationResult.SuccessRehashNeeded)
        {
            user.PasswordHash = hasher.HashPassword(user, form.Password);
            await db.SaveChangesAsync();
        }
        var claims = new[] { new Claim(ClaimTypes.NameIdentifier, user.Id.ToString()),
            new Claim(ClaimTypes.Name, user.FullName), new Claim(ClaimTypes.Role, user.Role) };
        await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme,
            new ClaimsPrincipal(new ClaimsIdentity(claims, CookieAuthenticationDefaults.AuthenticationScheme)));
        return Url.IsLocalUrl(form.ReturnUrl) ? LocalRedirect(form.ReturnUrl!) : RedirectToAction("Index", "Home");
    }
    [AllowAnonymous, HttpGet]
    public IActionResult Register() => View(new RegisterForm());
    [AllowAnonymous, HttpPost]
    public async Task<IActionResult> Register(RegisterForm form)
    {
        if (!ModelState.IsValid)
        {
            return View(form);
        }

        var email = form.Email.Trim().ToLowerInvariant();
        if (await db.AppUsers.AnyAsync(u => u.Email == email))
        {
            ModelState.AddModelError(nameof(form.Email), "Bu e-posta ile kayıt mevcut.");
            return View(form);
        }
        // ViewModel'de Role veya ApartmentId yok; istemci yönetici hesabı açamaz.
        var user = new AppUser { FullName = form.FullName.Trim(), Email = email, Role = "Resident", CreatedAt = DateTime.UtcNow };
        user.PasswordHash = hasher.HashPassword(user, form.Password);
        db.AppUsers.Add(user);
        try
        {
            await db.SaveChangesAsync();
        }
        catch (DbUpdateException)
        {
            ModelState.AddModelError("", "Kayıt tamamlanamadı. E-postanızı kontrol edip tekrar deneyin.");
            return View(form);
        }
        TempData["Success"] = "Hesabınız oluşturuldu. Giriş yapabilirsiniz; dairenizi yönetici atayacaktır.";
        return RedirectToAction(nameof(Login));
    }
    [HttpPost]
    public async Task<IActionResult> Logout()
    {
        await HttpContext.SignOutAsync(CookieAuthenticationDefaults.AuthenticationScheme);
        return RedirectToAction(nameof(Login));
    }
    [AllowAnonymous, HttpGet]
    public IActionResult AccessDenied()
    {
        Response.StatusCode = 403;
        return View();
    }
}
