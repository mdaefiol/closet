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

function setPieceRotation(image, rotationDegrees) {
  if (typeof rotationDegrees !== "number" || !Number.isFinite(rotationDegrees) || Math.abs(rotationDegrees) > 360) {
    throw new Error("A rotação de cada peça precisa ser um número entre -360 e 360.");
  }

  const radians = (rotationDegrees * Math.PI) / 180;
  const fitScale = 1 / (Math.abs(Math.cos(radians)) + Math.abs(Math.sin(radians)));
  image.style.setProperty("--piece-rotation", `${rotationDegrees}deg`);
  image.style.setProperty("--piece-fit-scale", String(fitScale));
}

function createPieceCard(piece) {
  const card = document.createElement("article");
  card.className = "piece-card";

  const imageWrap = document.createElement("div");
  imageWrap.className = "piece-image-wrap";

  const image = document.createElement("img");
  image.className = "piece-image";
  setPieceRotation(image, piece.rotacao_graus);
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

  card.append(imageWrap, info);
  return card;
}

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

    catalogElement.replaceChildren(...pieces.map(createPieceCard));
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

loadCatalog();
window.setInterval(loadCatalog, 1500);
