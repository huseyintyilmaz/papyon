using System;
using System.Collections.Generic;
using Microsoft.EntityFrameworkCore;
using Papyon.Models;

namespace Papyon.Data;

public partial class PapyonDbContext : DbContext
{
    public PapyonDbContext(DbContextOptions<PapyonDbContext> options)
        : base(options)
    {
    }

    public virtual DbSet<Announcement> Announcements { get; set; }

    public virtual DbSet<Apartment> Apartments { get; set; }

    public virtual DbSet<AppUser> AppUsers { get; set; }

    public virtual DbSet<Charge> Charges { get; set; }

    public virtual DbSet<Payment> Payments { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Announcement>(entity =>
        {
            entity.HasKey(e => e.Id).HasName("Announcements_pkey");

            entity.Property(e => e.Body).HasMaxLength(4000);
            entity.Property(e => e.PublishedAt).HasDefaultValueSql("now()");
            entity.Property(e => e.Title).HasMaxLength(150);

            entity.HasOne(d => d.Author).WithMany(p => p.Announcements)
                .HasForeignKey(d => d.AuthorId)
                .OnDelete(DeleteBehavior.Restrict)
                .HasConstraintName("Announcements_AuthorId_fkey");
        });

        modelBuilder.Entity<Apartment>(entity =>
        {
            entity.HasKey(e => e.Id).HasName("Apartments_pkey");

            entity.HasIndex(e => e.Number, "Apartments_Number_key").IsUnique();

            entity.Property(e => e.Number).HasMaxLength(20);
            entity.Property(e => e.OwnerName).HasMaxLength(120);
        });

        modelBuilder.Entity<AppUser>(entity =>
        {
            entity.HasKey(e => e.Id).HasName("AppUsers_pkey");

            entity.HasIndex(e => e.Email, "AppUsers_Email_key").IsUnique();

            entity.HasIndex(e => e.ApartmentId, "IX_AppUsers_ApartmentId");

            entity.Property(e => e.CreatedAt).HasDefaultValueSql("now()");
            entity.Property(e => e.Email).HasMaxLength(200);
            entity.Property(e => e.FullName).HasMaxLength(120);
            entity.Property(e => e.Role).HasMaxLength(20);

            entity.HasOne(d => d.Apartment).WithMany(p => p.AppUsers)
                .HasForeignKey(d => d.ApartmentId)
                .OnDelete(DeleteBehavior.Restrict)
                .HasConstraintName("AppUsers_ApartmentId_fkey");
        });

        modelBuilder.Entity<Charge>(entity =>
        {
            entity.HasKey(e => e.Id).HasName("Charges_pkey");

            entity.HasIndex(e => new { e.ApartmentId, e.Period }, "Charges_ApartmentId_Period_key").IsUnique();

            entity.Property(e => e.Amount).HasPrecision(12, 2);
            entity.Property(e => e.Description).HasMaxLength(250);

            entity.HasOne(d => d.Apartment).WithMany(p => p.Charges)
                .HasForeignKey(d => d.ApartmentId)
                .OnDelete(DeleteBehavior.Restrict)
                .HasConstraintName("Charges_ApartmentId_fkey");
        });

        modelBuilder.Entity<Payment>(entity =>
        {
            entity.HasKey(e => e.Id).HasName("Payments_pkey");

            entity.HasIndex(e => e.ChargeId, "IX_Payments_ChargeId");

            entity.HasIndex(e => e.RequestId, "Payments_RequestId_key").IsUnique();

            entity.Property(e => e.Amount).HasPrecision(12, 2);
            entity.Property(e => e.Note).HasMaxLength(250);

            entity.HasOne(d => d.Charge).WithMany(p => p.Payments)
                .HasForeignKey(d => d.ChargeId)
                .OnDelete(DeleteBehavior.Restrict)
                .HasConstraintName("Payments_ChargeId_fkey");

            entity.HasOne(d => d.RecordedBy).WithMany(p => p.Payments)
                .HasForeignKey(d => d.RecordedById)
                .OnDelete(DeleteBehavior.Restrict)
                .HasConstraintName("Payments_RecordedById_fkey");
        });

        OnModelCreatingPartial(modelBuilder);
    }

    partial void OnModelCreatingPartial(ModelBuilder modelBuilder);
}
