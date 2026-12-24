using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class RoomCleaningConfiguration : IEntityTypeConfiguration<RoomCleaning>
{
    public void Configure(EntityTypeBuilder<RoomCleaning> builder)
    {
        builder.ToTable("room_cleanings");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.RoomId).HasColumnName("room_id");
        builder.Property(x => x.CleanerId).HasColumnName("cleaner_id");
        builder.Property(x => x.CleaningDate).HasColumnName("cleaning_date");
        builder.Property(x => x.Completed).HasColumnName("completed");

        builder.HasOne(x => x.Room).WithMany().HasForeignKey(x => x.RoomId);
        builder.HasOne(x => x.Cleaner).WithMany().HasForeignKey(x => x.CleanerId);
    }
}