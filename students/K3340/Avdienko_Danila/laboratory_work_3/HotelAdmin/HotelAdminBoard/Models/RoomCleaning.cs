namespace HotelAdminBoard.Models;

public class RoomCleaning
{
    public int Id { get; set; }
    public int RoomId { get; set; }
    public int CleanerId { get; set; }
    public DateOnly CleaningDate { get; set; }
    public bool Completed { get; set; }

    public Room Room { get; set; } = null!;
    public Cleaner Cleaner { get; set; } = null!;
}