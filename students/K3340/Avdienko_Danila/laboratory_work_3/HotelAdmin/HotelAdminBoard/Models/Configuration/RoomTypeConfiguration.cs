using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class RoomTypeConfiguration : IEntityTypeConfiguration<RoomType>
{
    public void Configure(EntityTypeBuilder<RoomType> builder)
    {
        builder.ToTable("room_types");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.Name).HasColumnName("name").HasMaxLength(100);
        builder.Property(x => x.Capacity).HasColumnName("capacity");
        builder.Property(x => x.DailyFee).HasColumnName("daily_fee").HasPrecision(10, 2);
        
        builder.HasIndex(x => x.Name).IsUnique();
        builder.HasIndex(x => x.Capacity).IsUnique();
    }
}