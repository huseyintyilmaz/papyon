using System;
using System.Collections.Generic;

namespace Papyon.Models;

public partial class Apartment
{
    public int Id { get; set; }

    public string Number { get; set; } = null!;

    public int Floor { get; set; }

    public string OwnerName { get; set; } = null!;

    public virtual ICollection<AppUser> AppUsers { get; set; } = new List<AppUser>();

    public virtual ICollection<Charge> Charges { get; set; } = new List<Charge>();
}
