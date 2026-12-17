namespace HotelAdminBoard.DTO;

public class StayDto
{
    public int Id { get; set; }
    public int GuestId { get; set; }
    public int RoomId { get; set; }
    public string DepartureCity { get; set; } = string.Empty;
    public DateOnly CheckIn { get; set; }
    public DateOnly? CheckOut { get; set; }
}