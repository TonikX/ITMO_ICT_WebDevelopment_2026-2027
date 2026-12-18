using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class GuestConfiguration : IEntityTypeConfiguration<Guest>
{
    public void Configure(EntityTypeBuilder<Guest> builder)
    {
        builder.ToTable("guests");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.UserId).HasColumnName("user_id");
        builder.Property(x => x.PassportNumber).HasColumnName("passport_number").HasMaxLength(30);
        builder.Property(x => x.LastName).HasColumnName("last_name").HasMaxLength(100);
        builder.Property(x => x.FirstName).HasColumnName("first_name").HasMaxLength(100);
        builder.Property(x => x.MiddleName).HasColumnName("middle_name").HasMaxLength(100);
        builder.Property(x => x.ResidenceCity).HasColumnName("residence_city").HasMaxLength(100);
        builder.HasIndex(x => x.PassportNumber).IsUnique();
        
        builder.HasOne<User>().WithOne().HasForeignKey<Guest>(x => x.UserId);
    }
}