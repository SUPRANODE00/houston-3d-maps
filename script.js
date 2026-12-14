const locations = document.querySelectorAll(".location");
const locationType = document.getElementById("locationType");
const locationName = document.getElementById("locationName");
const locationDetail = document.getElementById("locationDetail");
const reserveButton = document.getElementById("reserveLocation");
const mapStage = document.getElementById("mapStage");
const locationFilter = document.getElementById("locationFilter");

function selectLocation(location) {
  locations.forEach((item) => item.classList.toggle("active", item === location));
  locationType.textContent = location.dataset.type;
  locationName.textContent = location.dataset.name;
  locationDetail.textContent = location.dataset.detail;
}

locations.forEach((location) => {
  location.addEventListener("click", () => {
    selectLocation(location);
  });
});

reserveButton.addEventListener("click", () => {
  const query = new URLSearchParams({
    template: "location-proposal.yml",
    title: `Location proposal: ${locationName.textContent}`,
    location: locationName.textContent,
    category: locationType.textContent,
    details: "This is an illustrative demo location, not a real reservation.",
  });
  window.location.assign(`https://github.com/SUPRANODE00/houston-3d-maps/issues/new?${query}`);
});

locationFilter.addEventListener("change", () => {
  const visibleLocations = [...locations].filter((location) => {
    const visible = locationFilter.value === "all" || location.dataset.type === locationFilter.value;
    location.hidden = !visible;
    return visible;
  });

  if (!visibleLocations.some((location) => location.classList.contains("active"))) {
    if (visibleLocations.length) selectLocation(visibleLocations[0]);
    else {
      locationType.textContent = "No locations";
      locationName.textContent = "No matching demo locations";
      locationDetail.textContent = "Choose another category to view its markers.";
    }
  }
});

document.getElementById("resetView").addEventListener("click", () => {
  mapStage.style.transform = "none";
});
