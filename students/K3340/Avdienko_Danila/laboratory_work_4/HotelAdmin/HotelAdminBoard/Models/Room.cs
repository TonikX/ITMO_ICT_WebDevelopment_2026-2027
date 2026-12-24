namespace HotelAdminBoard.Models;

public class Room
{
    public int Id { get; set; }
    public required string Number { get; set; }
    public int FloorNumber { get; set; }
    public int RoomTypeId { get; set; }
    public int PhoneNumber { get; set; }

    public RoomType RoomType { get; set; } = null!;
}