using System.Globalization;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Localization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.Models;
using Papyon.Services;

var builder = WebApplication.CreateBuilder(args);
// DI: Her HTTP isteğine kendi DbContext'i verilir; controller new ile üretmez.
builder.Services.AddDbContext<PapyonDbContext>(options => options.UseNpgsql(
    builder.Configuration.GetConnectionString("Papyon")
    ?? throw new InvalidOperationException("Papyon bağlantısı tanımlı değil. scripts/start.sh kullanın.")));
builder.Services.AddScoped<IPasswordHasher<AppUser>, PasswordHasher<AppUser>>();
builder.Services.AddControllersWithViews(options =>
{
    options.Filters.Add(new AutoValidateAntiforgeryTokenAttribute());
    // Boş sayı/tarih ve hatalı form değerlerinde altyapının İngilizce mesajlarını kullanma.
    var messages = options.ModelBindingMessageProvider;
    messages.SetMissingBindRequiredValueAccessor(_ => "Bu alanı doldurun.");
    messages.SetMissingKeyOrValueAccessor(() => "Bu alanı doldurun.");
    messages.SetMissingRequestBodyRequiredValueAccessor(() => "Form bilgilerini gönderin.");
    messages.SetValueMustNotBeNullAccessor(_ => "Bu alanı doldurun.");
    messages.SetAttemptedValueIsInvalidAccessor((_, _) => "Bu alan için geçerli bir değer girin.");
    messages.SetNonPropertyAttemptedValueIsInvalidAccessor(_ => "Geçerli bir değer girin.");
    messages.SetUnknownValueIsInvalidAccessor(_ => "Bu alan için geçerli bir değer girin.");
    messages.SetNonPropertyUnknownValueIsInvalidAccessor(() => "Geçerli bir değer girin.");
    messages.SetValueIsInvalidAccessor(_ => "Geçerli bir değer girin.");
    messages.SetValueMustBeANumberAccessor(_ => "Bu alana bir sayı girin.");
    messages.SetNonPropertyValueMustBeANumberAccessor(() => "Bir sayı girin.");
});
builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme).AddCookie(options =>
{
    options.Cookie.Name = "Papyon.Session";
    options.Cookie.HttpOnly = true;
    options.Cookie.SameSite = SameSiteMode.Lax;
    options.LoginPath = "/Account/Login";
    options.AccessDeniedPath = "/Account/AccessDenied";
    options.ExpireTimeSpan = TimeSpan.FromHours(2);
    options.SlidingExpiration = true;
    options.Events.OnValidatePrincipal = async context =>
    {
        // Silinen veya rolü değişen kullanıcı eski cookie ile erişemez.
        var db = context.HttpContext.RequestServices.GetRequiredService<PapyonDbContext>();
        var idText = context.Principal?.FindFirst(System.Security.Claims.ClaimTypes.NameIdentifier)?.Value;
        if (!int.TryParse(idText, out var id) || !await db.AppUsers.AnyAsync(u =>
            u.Id == id && u.Role == context.Principal!.FindFirst(System.Security.Claims.ClaimTypes.Role)!.Value))
        {
            context.RejectPrincipal();
        }
    };
});
builder.Services.AddAuthorization(options => options.FallbackPolicy =
    new Microsoft.AspNetCore.Authorization.AuthorizationPolicyBuilder().RequireAuthenticatedUser().Build());
var app = builder.Build();
// Örnek veriler yalnız açıkça istenen kurulum komutunda eklenir; şema burada oluşturulmaz.
if (args.Contains("--seed-demo"))
{
    using var scope = app.Services.CreateScope();
    await DemoSeeder.SeedAsync(scope.ServiceProvider);
    return;
}
app.UseExceptionHandler("/Home/Error");
var turkish = new CultureInfo("tr-TR");
app.UseRequestLocalization(new RequestLocalizationOptions
{
    DefaultRequestCulture = new RequestCulture(turkish),
    SupportedCultures = [turkish],
    SupportedUICultures = [turkish],
    RequestCultureProviders = []
});
app.UseStaticFiles();
app.UseRouting();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllerRoute("default", "{controller=Home}/{action=Index}/{id?}");
app.Run();
public partial class Program
{
}
