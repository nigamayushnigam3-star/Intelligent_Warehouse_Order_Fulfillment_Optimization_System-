import { ComponentFixture, TestBed } from '@angular/core/testing';
import { Fulfillment } from './fulfillment';

describe('Fulfillment', () => {
  let component: Fulfillment;
  let fixture: ComponentFixture<Fulfillment>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Fulfillment],
    }).compileComponents();

    fixture = TestBed.createComponent(Fulfillment);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
