namespace HotelAdminBoard.Models;

public class Stay
{
    public int Id { get; set; }
    public int GuestId { get; set; }
    public int RoomId { get; set; }
    public required string DepartureCity { get; set; }
    public DateOnly CheckIn { get; set; }
    public DateOnly? CheckOut { get; set; }

    public Guest Guest { get; set; } = null!;
    public Room Room { get; set; } = null!;
}