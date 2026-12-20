using System;
using System.Collections.Generic;

namespace Papyon.Models;

public partial class AppUser
{
    public int Id { get; set; }

    public string FullName { get; set; } = null!;

    public string Email { get; set; } = null!;

    public string PasswordHash { get; set; } = null!;

    public string Role { get; set; } = null!;

    public int? ApartmentId { get; set; }

    public DateTime CreatedAt { get; set; }

    public virtual ICollection<Announcement> Announcements { get; set; } = new List<Announcement>();

    public virtual Apartment? Apartment { get; set; }

    public virtual ICollection<Payment> Payments { get; set; } = new List<Payment>();
}
