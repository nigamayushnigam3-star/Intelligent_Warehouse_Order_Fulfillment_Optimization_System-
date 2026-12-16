
import { Component } from '@angular/core';

@Component({
  selector: 'app-inventory',
  standalone: true,
  imports: [],
  templateUrl: './inventory.html',
  styleUrl: './inventory.scss'
})
export class Inventory {

  inventoryItems = [
    {
      inventoryId: 1,
      productName: 'Laptop',
      warehouseName: 'Delhi Warehouse',
      availableQuantity: 50,
      reservedQuantity: 10
    },
    {
      inventoryId: 2,
      productName: 'Keyboard',
      warehouseName: 'Noida Warehouse',
      availableQuantity: 100,
      reservedQuantity: 20
    },
    {
      inventoryId: 3,
      productName: 'Mouse',
      warehouseName: 'Delhi Warehouse',
      availableQuantity: 75,
      reservedQuantity: 15
    }
  ];

getTotalAvailable(): number {
  return this.inventoryItems.reduce(
    (total, item) => total + item.availableQuantity,
    0
  );
}

getTotalReserved(): number {
  return this.inventoryItems.reduce(
    (total, item) => total + item.reservedQuantity,
    0
  );
}

}
