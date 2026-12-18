const categoryNames = {
  bottoms: "Parte de baixo",
  tops: "Blusas",
  shoes: "Calçados",
  purses: "Bolsas",
};

const characteristicNames = {
  estilo: "Estilo",
  estampa: "Estampa",
  alca: "Alça",
  mangas: "Mangas",
  modelagem: "Modelagem",
};

const catalogElement = document.querySelector("#catalog");
const countElement = document.querySelector("#piece-count");
const messageElement = document.querySelector("#load-message");
const categoryFiltersElement = document.querySelector("#category-filters");
const outfitLayersElement = document.querySelector("#outfit-layers");
const outfitItemsElement = document.querySelector("#outfit-items");
const outfitEmptyElement = document.querySelector("#outfit-empty");
const outfitCountElement = document.querySelector("#outfit-item-count");
const clearOutfitButton = document.querySelector("#clear-outfit");
const mannequinElement = document.querySelector("#mannequin-body");

let selectedCategory = "all";
let catalogPieces = [];
const selectedPieces = new Map();

function setPieceTransform(image, rotationDegrees, scale = 1, offsetX = 0, offsetY = 0) {
  if (typeof rotationDegrees !== "number" || !Number.isFinite(rotationDegrees) || Math.abs(rotationDegrees) > 360) {
    throw new Error("A rotação de cada peça precisa ser um número entre -360 e 360.");
  }
  if (typeof scale !== "number" || !Number.isFinite(scale) || scale < 0.1 || scale > 3) {
    throw new Error("A escala da roupa precisa ser um número entre 0,1 e 3.");
  }
  for (const [name, value] of [["horizontal", offsetX], ["vertical", offsetY]]) {
    if (typeof value !== "number" || !Number.isFinite(value) || Math.abs(value) > 100) {
      throw new Error(`O deslocamento ${name} precisa ser um número entre -100 e 100.`);
    }
  }

  const radians = (rotationDegrees * Math.PI) / 180;
  const fitScale = scale / (Math.abs(Math.cos(radians)) + Math.abs(Math.sin(radians)));
  image.style.setProperty("--piece-rotation", `${rotationDegrees}deg`);
  image.style.setProperty("--piece-fit-scale", String(fitScale));
  image.style.setProperty("--piece-x", `${offsetX}%`);
  image.style.setProperty("--piece-y", `${offsetY}%`);
}

function loadCustomMannequin() {
  const customMannequin = new Image();
  customMannequin.addEventListener("load", () => {
    if (!mannequinElement.src.endsWith("/assets/boneco.png")) {
      mannequinElement.src = "/assets/boneco.png";
    }
  });
  customMannequin.addEventListener("error", () => {
    if (mannequinElement.src.endsWith("/assets/boneco.png")) {
      mannequinElement.src = "/assets/boneco.svg";
    }
  });
  customMannequin.src = "/assets/boneco.png";
}

function createPieceCard(piece) {
  const card = document.createElement("article");
  card.className = "piece-card";

  const imageWrap = document.createElement("div");
  imageWrap.className = "piece-image-wrap";

  const image = document.createElement("img");
  image.className = "piece-image";
  setPieceTransform(image, piece.rotacao_graus);
  const imagePath = piece.imagem_filtrada ?? piece.imagem_original ?? piece.imagem;
  image.src = `/${imagePath}`;
  if (piece.imagem_original && imagePath !== piece.imagem_original) {
    image.addEventListener("error", () => {
      image.src = `/${piece.imagem_original}`;
    }, { once: true });
  }
  image.alt = piece.nome;
  image.loading = "lazy";
  image.decoding = "async";

  const category = document.createElement("span");
  category.className = "piece-category";
  category.textContent = categoryNames[piece.categoria] ?? piece.categoria;

  imageWrap.append(image, category);

  const info = document.createElement("div");
  info.className = "piece-info";

  const type = document.createElement("p");
  type.className = "piece-type";
  type.textContent = piece.tipo;

  const name = document.createElement("h3");
  name.className = "piece-name";
  name.textContent = piece.nome;

  const color = document.createElement("p");
  color.className = "piece-color";
  color.textContent = `Cor: ${piece.cor}`;

  const tags = document.createElement("div");
  tags.className = "piece-tags";

  for (const [key, value] of Object.entries(piece.caracteristicas ?? {})) {
    const tag = document.createElement("span");
    tag.className = "piece-tag";
    tag.textContent = `${characteristicNames[key] ?? key}: ${value}`;
    tags.append(tag);
  }

  info.append(type, name, color);
  if (tags.childElementCount > 0) {
    info.append(tags);
  }

  const isWorn = selectedPieces.get(piece.categoria)?.id === piece.id;
  const wearButton = document.createElement("button");
  wearButton.className = "wear-button";
  wearButton.type = "button";
  wearButton.setAttribute("aria-pressed", String(isWorn));
  wearButton.textContent = isWorn ? "Tirar do look" : "Vestir";
  wearButton.addEventListener("click", () => togglePiece(piece));
  info.append(wearButton);

  card.append(imageWrap, info);
  return card;
}

function togglePiece(piece) {
  if (selectedPieces.get(piece.categoria)?.id === piece.id) {
    selectedPieces.delete(piece.categoria);
  } else {
    selectedPieces.set(piece.categoria, piece);
  }

  renderCatalog();
  renderOutfit();
}

function createOutfitLayer(piece) {
  const image = document.createElement("img");
  image.className = `outfit-layer outfit-layer--${piece.categoria}`;
  const imagePath = piece.imagem_filtrada ?? piece.imagem_original ?? piece.imagem;
  image.src = `/${imagePath}`;
  if (piece.imagem_original && imagePath !== piece.imagem_original) {
    image.addEventListener("error", () => {
      image.src = `/${piece.imagem_original}`;
    }, { once: true });
  }
  image.alt = "";
  image.setAttribute("aria-hidden", "true");
  image.decoding = "async";

  const extraRotation = piece.categoria === "shoes" ? 90 : 0;
  const requestedRotation = (piece.rotacao_graus ?? 0) + extraRotation;
  const normalizedRotation = ((requestedRotation + 180) % 360 + 360) % 360 - 180;
  setPieceTransform(image, normalizedRotation, piece.escala_roupa, piece.posicao_x, piece.posicao_y);
  return image;
}

function renderOutfit() {
  const pieces = [...selectedPieces.values()];
  outfitLayersElement.replaceChildren(...pieces.map(createOutfitLayer));
  outfitItemsElement.replaceChildren(...pieces.map((piece) => {
    const item = document.createElement("li");
    item.className = "outfit-item";

    const name = document.createElement("span");
    name.textContent = piece.nome;

    const removeButton = document.createElement("button");
    removeButton.className = "remove-outfit-item";
    removeButton.type = "button";
    removeButton.textContent = "Tirar";
    removeButton.setAttribute("aria-label", `Tirar ${piece.nome} do look`);
    removeButton.addEventListener("click", () => togglePiece(piece));

    item.append(name, removeButton);
    return item;
  }));
  outfitEmptyElement.hidden = pieces.length > 0;
  outfitCountElement.textContent = `${pieces.length} ${pieces.length === 1 ? "peça" : "peças"}`;
  clearOutfitButton.disabled = pieces.length === 0;
}

clearOutfitButton.addEventListener("click", () => {
  selectedPieces.clear();
  renderCatalog();
  renderOutfit();
});

function renderCatalog() {
  const visiblePieces = selectedCategory === "all"
    ? catalogPieces
    : catalogPieces.filter((piece) => piece.categoria === selectedCategory);
  const cards = visiblePieces.map(createPieceCard);

  if (catalogPieces.length > 0 && visiblePieces.length === 0) {
    const emptyMessage = document.createElement("p");
    emptyMessage.className = "empty-category";
    emptyMessage.textContent = "Ainda não há peças nesta categoria.";
    cards.push(emptyMessage);
  }

  catalogElement.replaceChildren(...cards);
}

categoryFiltersElement.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-category]");
  if (!button) {
    return;
  }

  selectedCategory = button.dataset.category;
  for (const filter of categoryFiltersElement.querySelectorAll("button[data-category]")) {
    filter.setAttribute("aria-pressed", String(filter === button));
  }
  renderCatalog();
});

let lastCatalogContent = null;
let lastCatalogCount = 0;
let catalogRequestPending = false;
let lastCatalogError = null;

async function loadCatalog() {
  if (catalogRequestPending) {
    return;
  }
  catalogRequestPending = true;

  try {
    const response = await fetch("/catalogo.json", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`Falha ao carregar o catálogo (HTTP ${response.status})`);
    }

    const catalogContent = await response.text();
    if (catalogContent === lastCatalogContent) {
      lastCatalogError = null;
      messageElement.classList.remove("is-error");
      messageElement.textContent = lastCatalogCount === 0 ? "Seu catálogo ainda está vazio." : "";
      return;
    }

    const pieces = JSON.parse(catalogContent);
    if (!Array.isArray(pieces)) {
      throw new Error("O catálogo precisa ser uma lista de peças.");
    }

    catalogPieces = pieces;
    for (const [category, selectedPiece] of selectedPieces) {
      const currentPiece = pieces.find((piece) => piece.id === selectedPiece.id);
      if (currentPiece) {
        selectedPieces.set(category, currentPiece);
      } else {
        selectedPieces.delete(category);
      }
    }
    renderCatalog();
    renderOutfit();
    countElement.textContent = `${pieces.length} ${pieces.length === 1 ? "peça" : "peças"}`;
    messageElement.textContent = pieces.length === 0 ? "Seu catálogo ainda está vazio." : "";
    messageElement.classList.remove("is-error");
    lastCatalogContent = catalogContent;
    lastCatalogCount = pieces.length;
    lastCatalogError = null;
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : String(error);
    if (errorMessage !== lastCatalogError) {
      console.error("Não foi possível atualizar o catálogo:", error);
    }
    lastCatalogError = errorMessage;
    if (lastCatalogContent === null) {
      countElement.textContent = "Catálogo indisponível";
      messageElement.textContent = "Não foi possível carregar as peças. Confirme se o servidor Python está rodando.";
    } else {
      messageElement.textContent = "Não foi possível ler a última alteração. Mantendo o catálogo anterior e tentando novamente.";
    }
    messageElement.classList.add("is-error");
  } finally {
    catalogRequestPending = false;
  }
}

loadCustomMannequin();
window.addEventListener("focus", loadCustomMannequin);

loadCatalog();
window.setInterval(loadCatalog, 1500);
