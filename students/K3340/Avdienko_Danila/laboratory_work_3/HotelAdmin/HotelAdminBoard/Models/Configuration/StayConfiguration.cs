using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class StayConfiguration : IEntityTypeConfiguration<Stay>
{
    public void Configure(EntityTypeBuilder<Stay> builder)
    {
        builder.ToTable("stays");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.GuestId).HasColumnName("guest_id");
        builder.Property(x => x.RoomId).HasColumnName("room_id");
        builder.Property(x => x.DepartureCity).HasColumnName("departure_city").HasMaxLength(100);
        builder.Property(x => x.CheckIn).HasColumnName("check_in");
        builder.Property(x => x.CheckOut).HasColumnName("check_out");

        builder.HasOne(x => x.Guest).WithMany().HasForeignKey(x => x.GuestId);
        builder.HasOne(x => x.Room).WithMany().HasForeignKey(x => x.RoomId);
    }
}