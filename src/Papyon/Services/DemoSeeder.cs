using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using Papyon.Data;
using Papyon.Models;
namespace Papyon.Services;

public static class DemoSeeder
{
    public static async Task SeedAsync(IServiceProvider services)
    {
        var db = services.GetRequiredService<PapyonDbContext>();
        var hasher = services.GetRequiredService<IPasswordHasher<AppUser>>();
        await using var tx = await db.Database.BeginTransactionAsync();
        for (var i = 1; i <= 8; i++)
        {
            if (!await db.Apartments.AnyAsync(a => a.Number == i.ToString()))
            {
                db.Apartments.Add(new Apartment { Number = i.ToString(), Floor = (i - 1) / 2, OwnerName = $"Örnek Mülk Sahibi {i}" });
            }
        }

        await db.SaveChangesAsync();
        async Task<AppUser> User(string email, string name, string role, string? apartment)
        {
            var existing = await db.AppUsers.SingleOrDefaultAsync(u => u.Email == email);
            if (existing != null)
            {
                return existing;
            }

            var user = new AppUser
            {
                Email = email,
                FullName = name,
                Role = role,
                CreatedAt = DateTime.UtcNow,
                ApartmentId = apartment == null ? null : (await db.Apartments.SingleAsync(a => a.Number == apartment)).Id
            };
            user.PasswordHash = hasher.HashPassword(user, "Papyon123!"); // Yalnız yerel demo parolası.
            db.AppUsers.Add(user);
            await db.SaveChangesAsync();
            return user;
        }
        var manager = await User("yonetici@papyon.test", "Deniz Yönetici", "Manager", null);
        await User("sakin@papyon.test", "Ece Yılmaz", "Resident", "1");
        await User("diger@papyon.test", "Ali Demir", "Resident", "2");
        foreach (var apartment in await db.Apartments.ToListAsync())
        {
            var period = new DateOnly(2026, 12, 1);
            if (!await db.Charges.AnyAsync(c => c.ApartmentId == apartment.Id && c.Period == period))
            {
                db.Charges.Add(new Charge
                {
                    ApartmentId = apartment.Id,
                    Period = period,
                    Amount = 1250m,
                    DueDate = new DateOnly(2026, 12, 15),
                    Description = "Aralık ayı apartman aidatı"
                });
            }
        }
        if (!await db.Announcements.AnyAsync())
        {
            db.Announcements.Add(new Announcement
            {
                Title = "Papyon'a hoş geldiniz",
                Body = "Aidat ve ödeme bilgilerinizi buradan takip edebilirsiniz. Yönetim toplantımız 12 Aralık saat 19.00'da giriş katındadır.",
                AuthorId = manager.Id,
                PublishedAt = DateTime.UtcNow
            });
        }

        await db.SaveChangesAsync();
        await tx.CommitAsync();
        Console.WriteLine("Yerel demo verileri hazır. Var olan kayıtlar sıfırlanmadı.");
    }
}
