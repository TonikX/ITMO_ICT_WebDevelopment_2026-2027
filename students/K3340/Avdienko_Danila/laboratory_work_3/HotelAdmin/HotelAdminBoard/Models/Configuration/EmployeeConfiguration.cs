using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HotelAdminBoard.Models.Configuration;

public class EmployeeConfiguration : IEntityTypeConfiguration<Employee>
{
    public void Configure(EntityTypeBuilder<Employee> builder)
    {
        builder.ToTable("employees");
        builder.Property(x => x.Id).HasColumnName("id");
        builder.Property(x => x.UserId).HasColumnName("user_id");
        builder.Property(x => x.LastName).HasColumnName("last_name").HasMaxLength(100);
        builder.Property(x => x.FirstName).HasColumnName("first_name").HasMaxLength(100);
        builder.Property(x => x.MiddleName).HasColumnName("middle_name").HasMaxLength(100);
        builder.Property(x => x.HiredOn).HasColumnName("hired_on");
        builder.Property(x => x.DismissedOn).HasColumnName("dismissed_on");

        builder.HasOne<User>().WithOne().HasForeignKey<Employee>(x => x.UserId);
    }
}