using System.Security.Claims;
using HotelAdminBoard.Data;
using HotelAdminBoard.DTO.Requests;
using HotelAdminBoard.Models;
using Microsoft.AspNetCore.Authentication.BearerToken;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace HotelAdminBoard.Controllers;

[ApiController]
[Route("api/auth")]
public class AuthController : ControllerBase
{
    private readonly AppDbContext _db;
    private readonly PasswordHasher<User> _hasher = new PasswordHasher<User>();

    public AuthController(AppDbContext db)
    {
        _db = db;
    }

    [AllowAnonymous]
    [HttpPost("register")]
    public async Task<IActionResult> Register(CredentialRequest request)
    {
        string email = request.Email.Trim().ToLowerInvariant();

        if (email.Length == 0 || email.Length > 255 || string.IsNullOrWhiteSpace(request.Password))
        {
            return BadRequest("Укажите email и пароль");
        }

        if (await _db.Users.AnyAsync(user => user.Email == email))
        {
            return Conflict("Пользователь уже зарегистрирован");
        }

        User user = new User { Email = email, PasswordHash = string.Empty };

        // сохраняем хеш пароля
        user.PasswordHash = _hasher.HashPassword(user, request.Password);
        _db.Users.Add(user);
        await _db.SaveChangesAsync();

        return NoContent();
    }

    [AllowAnonymous]
    [HttpPost("login")]
    public async Task<IActionResult> Login(CredentialRequest request)
    {
        string email = request.Email.Trim().ToLowerInvariant();
        User? user = await _db.Users.FirstOrDefaultAsync(user => user.Email == email);

        if (user == null || _hasher.VerifyHashedPassword(user, user.PasswordHash, request.Password) ==
                PasswordVerificationResult.Failed)
        {
            return Unauthorized("Неверный email или пароль");
        }

        // кладем id и email в токен
        Claim[] claims =
        {
            new Claim(ClaimTypes.NameIdentifier, user.Id.ToString()),
            new Claim(ClaimTypes.Email, user.Email)
        };

        ClaimsIdentity identity = new ClaimsIdentity(claims, BearerTokenDefaults.AuthenticationScheme);

        return SignIn(new ClaimsPrincipal(identity));
    }

    [HttpGet("me")]
    public IActionResult Me()
    {
        string? email = User.FindFirstValue(ClaimTypes.Email);

        if (!int.TryParse(User.FindFirstValue(ClaimTypes.NameIdentifier), out int id) || email == null)
        {
            return Unauthorized();
        }

        return Ok(new { Id = id, Email = email });
    }
    
    [HttpPatch("me")]
    public async Task<IActionResult> UpdateCredentials(UpdateCredentialsRequest request)
    {
        if (!int.TryParse(User.FindFirstValue(ClaimTypes.NameIdentifier), out int id))
        {
            return Unauthorized();
        }

        User? user = await _db.Users.FindAsync(id); // берём id текущего пользователя из токена
        if (user == null || _hasher.VerifyHashedPassword(user, user.PasswordHash, request.CurrentPassword) ==
            PasswordVerificationResult.Failed)
        {
            return Unauthorized("Неверный текущий пароль");
        }

        string email = request.Email.Trim().ToLowerInvariant();
        if (email.Length == 0 || email.Length > 255)
        {
            return BadRequest("Укажите почту");
        }

        if (await _db.Users.AnyAsync(other => other.Id != id && other.Email == email))
        {
            return Conflict("Эта почта уже занята");
        }

        user.Email = email;
        if (!string.IsNullOrWhiteSpace(request.NewPassword))
        {
            user.PasswordHash = _hasher.HashPassword(user, request.NewPassword); // сохраняем хеш нового пароля
        }

        await _db.SaveChangesAsync();
        return NoContent();
    }
}