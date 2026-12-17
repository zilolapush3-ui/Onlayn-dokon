const API_URL = "/api/products/";

function cardParts(product) {
  const price = Number(product.price).toLocaleString("uz-UZ");
  return [product.name, product.category_name, `${price} so'm, omborda ${product.stock} ta`];
}

