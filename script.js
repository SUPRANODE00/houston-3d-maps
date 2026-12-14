const locations = document.querySelectorAll(".location");
const locationType = document.getElementById("locationType");
const locationName = document.getElementById("locationName");
const locationDetail = document.getElementById("locationDetail");
const reserveButton = document.getElementById("reserveLocation");
const mapStage = document.getElementById("mapStage");

locations.forEach((location) => {
  location.addEventListener("click", () => {
    locations.forEach((item) => item.classList.remove("active"));
    location.classList.add("active");
    locationType.textContent = location.dataset.type;
    locationName.textContent = location.dataset.name;
    locationDetail.textContent = location.dataset.detail;
  });
});

reserveButton.addEventListener("click", () => {
  const name = encodeURIComponent(locationName.textContent);
  window.open(
    `https://github.com/SUPRANODE00/houston-3d-maps/issues/new?title=${encodeURIComponent("Location reservation: ")}${name}`,
    "_blank",
  );
});

document.getElementById("resetView").addEventListener("click", () => {
  mapStage.style.transform = "none";
});
