namespace HotelAdminBoard.DTO.Requests;

public class CredentialRequest
{
    public required string Email { get; set; } 
    public required string Password { get; set; }
}