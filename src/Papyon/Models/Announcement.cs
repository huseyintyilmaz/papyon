using System;
using System.Collections.Generic;

namespace Papyon.Models;

public partial class Announcement
{
    public int Id { get; set; }

    public string Title { get; set; } = null!;

    public string Body { get; set; } = null!;

    public DateTime PublishedAt { get; set; }

    public int AuthorId { get; set; }

    public virtual AppUser Author { get; set; } = null!;
}
