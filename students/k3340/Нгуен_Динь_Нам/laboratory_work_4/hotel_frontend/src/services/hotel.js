import api from "./api";

function getToday() {
  const date = new Date();

  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

export async function getRooms() {
  const [rooms, types, floors, stays] = await Promise.all([
    api.get("/api/rooms/"),
    api.get("/api/room-types/"),
    api.get("/api/floors/"),
    api.get("/api/stays/"),
  ]);

  const today = getToday();

  return rooms.data.map((room) => {
    const type = types.data.find((item) => item.id === room.room_type);

    const floor = floors.data.find((item) => item.id === room.floor);

    const occupied = stays.data.filter(
      (stay) =>
        stay.room === room.id &&
        stay.check_in <= today &&
        (!stay.check_out || stay.check_out > today),
    ).length;

    const freePlaces = Math.max(0, type.capacity - occupied);

    return {
      ...room,
      floorNumber: floor.number,
      typeName: type.name,
      capacity: type.capacity,
      price: type.price_per_day,
      occupied,
      freePlaces,
    };
  });
}
