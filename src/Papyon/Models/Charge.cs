using System;
using System.Collections.Generic;

namespace Papyon.Models;

public partial class Charge
{
    public int Id { get; set; }

    public int ApartmentId { get; set; }

    public DateOnly Period { get; set; }

    public decimal Amount { get; set; }

    public DateOnly DueDate { get; set; }

    public string Description { get; set; } = null!;

    public virtual Apartment Apartment { get; set; } = null!;

    public virtual ICollection<Payment> Payments { get; set; } = new List<Payment>();
}
