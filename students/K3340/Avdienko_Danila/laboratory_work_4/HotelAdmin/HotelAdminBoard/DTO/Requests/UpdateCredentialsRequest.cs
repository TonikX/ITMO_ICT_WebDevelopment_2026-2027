namespace HotelAdminBoard.DTO.Requests;

public class UpdateCredentialsRequest
{
    public required string Email { get; set; }
    public required string CurrentPassword { get; set; }
    public string? NewPassword { get; set; }
}