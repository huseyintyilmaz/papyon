using Papyon.Models;
namespace Papyon.ViewModels;

public record DashboardPage(int ApartmentCount, int ResidentCount, decimal Total, decimal Paid,
    List<Announcement> Announcements, bool HasApartment);
public record ChargeRow(int Id, string ApartmentNumber, DateOnly Period, DateOnly DueDate,
    decimal Amount, decimal Paid, string Description)
{
    public decimal Balance => Amount - Paid;
    public string Status => Balance == 0 ? "Ödendi" : Paid > 0 ? "Kısmi ödendi" : "Ödenmedi";
}
public record ChargesPage(string? Period, string? Status, List<ChargeRow> Rows, bool HasApartment);
public record ChargeDetailPage(ChargeRow Charge, List<Payment> Payments);
