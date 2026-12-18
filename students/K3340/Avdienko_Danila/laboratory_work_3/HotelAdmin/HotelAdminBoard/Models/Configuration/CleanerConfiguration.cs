using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class CleanerConfiguration : IEntityTypeConfiguration<Cleaner>
{
    public void Configure(EntityTypeBuilder<Cleaner> builder)
    {
        builder.ToTable("cleaners");
        builder.HasKey(x => x.EmployeeId);
        builder.Property(x => x.EmployeeId).HasColumnName("employee_id");

        builder.HasOne(x => x.Employee).WithOne().HasForeignKey<Cleaner>(x => x.EmployeeId);
    }
}
