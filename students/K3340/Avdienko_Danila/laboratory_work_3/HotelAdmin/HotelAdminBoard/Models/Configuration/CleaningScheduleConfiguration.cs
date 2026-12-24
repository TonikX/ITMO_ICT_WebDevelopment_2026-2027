using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class CleaningScheduleConfiguration : IEntityTypeConfiguration<CleaningSchedule>
{
    public void Configure(EntityTypeBuilder<CleaningSchedule> builder)
    {
        builder.ToTable("cleaning_schedules");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.CleanerId).HasColumnName("cleaner_id");
        builder.Property(x => x.FloorNumber).HasColumnName("floor_number");
        builder.Property(x => x.Weekday).HasColumnName("weekday");
        builder.Property(x => x.ValidFrom).HasColumnName("valid_from");
        builder.Property(x => x.ValidTo).HasColumnName("valid_to");

        builder.HasOne(x => x.Cleaner).WithMany().HasForeignKey(x => x.CleanerId);
    }
}
