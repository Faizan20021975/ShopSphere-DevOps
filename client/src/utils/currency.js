const numberFormatter = new Intl.NumberFormat("en-PK", {
  maximumFractionDigits: 2,
});

export function formatCurrency(amount) {
  return `PKR ${numberFormatter.format(Number(amount))}`;
}
