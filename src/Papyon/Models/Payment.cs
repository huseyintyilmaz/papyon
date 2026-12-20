using System;
using System.Collections.Generic;

namespace Papyon.Models;

public partial class Payment
{
    public int Id { get; set; }

    public int ChargeId { get; set; }

    public decimal Amount { get; set; }

    public DateOnly PaidOn { get; set; }

    public string Note { get; set; } = null!;

    public int RecordedById { get; set; }

    public Guid RequestId { get; set; }

    public virtual Charge Charge { get; set; } = null!;

    public virtual AppUser RecordedBy { get; set; } = null!;
}
