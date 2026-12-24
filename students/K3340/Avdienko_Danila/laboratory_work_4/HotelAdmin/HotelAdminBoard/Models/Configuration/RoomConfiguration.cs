using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class RoomConfiguration : IEntityTypeConfiguration<Room>
{
    public void Configure(EntityTypeBuilder<Room> builder)
    {
        builder.ToTable("rooms");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.Number).HasColumnName("number").HasMaxLength(10);
        builder.Property(x => x.FloorNumber).HasColumnName("floor_number");
        builder.Property(x => x.RoomTypeId).HasColumnName("room_type_id");
        builder.Property(x => x.PhoneNumber).HasColumnName("phone_number");
        builder.HasIndex(x => x.Number).IsUnique();
        builder.HasIndex(x => x.PhoneNumber).IsUnique();
        
        builder.HasOne(x => x.RoomType).WithMany().HasForeignKey(x => x.RoomTypeId);
    }
}