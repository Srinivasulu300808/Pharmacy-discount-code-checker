from coupons import apply_coupon, get_available_coupons
from errors import CouponError


def display_offers():
    """Display the sample pharmacy discount offers."""
    coupons = get_available_coupons()

    print("\n--------------- PHARMACY OFFERS ---------------")
    print(f'{"CODE":<16} {"OFFER":<15} {"MIN. BILL":<12} {"EXPIRY":<12} {"STATUS":<10}')
    print("-" * 70)

    for coupon in coupons:
        if coupon["discount_type"] == "percent":
            offer = f'{coupon["value"]:g}% off'
        else:
            offer = f'Rs.{coupon["value"]:g} off'

        status = "USED" if coupon["used"] else "AVAILABLE"
        audience = " (Senior)" if coupon["audience"] == "senior" else ""

        print(
            f'{coupon["code"]:<16} {offer + audience:<15} '
            f'Rs.{coupon["minimum"]:<9.2f} '
            f'{coupon["expiry"].strftime("%d-%m-%Y"):<12} {status:<10}'
        )

    print("-" * 70)


def check_and_apply_coupon():
    """Collect customer details and apply a valid coupon."""
    print("\n--------------- APPLY DISCOUNT ---------------")

    code = input("Enter discount code: ").strip()
    bill_amount = input("Enter medicine bill amount (Rs.): ").strip()
    customer_age = input("Enter customer age: ").strip()

    result = apply_coupon(code, bill_amount, customer_age)

    print("\n                 PHARMACY BILL")
    print("------------------------------------------")
    print(f'Coupon code       : {result["code"]}')
    print(f'Original amount   : Rs. {result["bill_amount"]:.2f}')
    print(f'Discount offer    : {result["discount_description"]}')
    print(f'Discount amount   : Rs. {result["discount"]:.2f}')
    print("------------------------------------------")
    print(f'Final amount      : Rs. {result["final_amount"]:.2f}')
    print("------------------------------------------")
    print("Coupon applied successfully!")
    print("This one-time coupon has now been marked as used.")


def main():
    print("=" * 48)
    print("       PHARMACY DISCOUNT CODE CHECKER")
    print("=" * 48)

    while True:
        print("\nMAIN MENU")
        print("1. View available discount codes")
        print("2. Enter and apply a discount code")
        print("3. Exit")

        choice = input("Enter your choice (1-3): ").strip()

        try:
            if choice == "1":
                display_offers()

            elif choice == "2":
                check_and_apply_coupon()

            elif choice == "3":
                print("Thank you for using the Pharmacy Discount Code Checker.")
                break

            else:
                print("Invalid choice. Please enter 1, 2 or 3.")

        except CouponError as error:
            print(f"\nCoupon error: {error}")
        except (ValueError, TypeError) as error:
            print(f"\nInvalid input: {error}")
        except OSError as error:
            print(f"\nFile error: {error}")
        except Exception as error:
            # Final safeguard so an unexpected input does not abruptly stop the menu.
            print(f"\nAn unexpected error occurred: {error}")


if __name__ == "__main__":
    main()
