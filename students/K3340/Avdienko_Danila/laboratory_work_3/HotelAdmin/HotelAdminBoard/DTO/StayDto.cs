namespace HotelAdminBoard.DTO;

public class StayDto
{
    public int Id { get; set; }
    public int GuestId { get; set; }
    public int RoomId { get; set; }
    public required string DepartureCity { get; set; }
    public DateOnly CheckIn { get; set; }
    public DateOnly? CheckOut { get; set; }
}