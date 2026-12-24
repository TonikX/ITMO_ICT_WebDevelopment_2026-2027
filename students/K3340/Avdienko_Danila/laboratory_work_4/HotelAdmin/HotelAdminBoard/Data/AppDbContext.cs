using HotelAdminBoard.Models;
using Microsoft.EntityFrameworkCore;

namespace HotelAdminBoard.Data;

public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options)
    {
    }

    public DbSet<User> Users => Set<User>();
    public DbSet<RoomType> RoomTypes => Set<RoomType>();
    public DbSet<Room> Rooms => Set<Room>();
    public DbSet<Guest> Guests => Set<Guest>();
    public DbSet<Stay> Stays => Set<Stay>();
    public DbSet<Employee> Employees => Set<Employee>();
    public DbSet<Cleaner> Cleaners => Set<Cleaner>();
    public DbSet<CleaningSchedule> CleaningSchedules => Set<CleaningSchedule>();
    public DbSet<RoomCleaning> RoomCleanings => Set<RoomCleaning>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.ApplyConfigurationsFromAssembly(typeof(AppDbContext).Assembly);
    }
}