
import java.util.Scanner;

class Bill {
    int billId;
    Customer customer;
    CartCreation cart;
    boolean couponApplied = false;

    Bill(int billId, Customer customer, CartCreation cart) {
        this.billId = billId;
        this.customer = customer;
        this.cart = cart;
    }

    double getSubtotal() {
        return cart.calculateSubtotal();
    }

    double getCustomerDiscount() {
        return Discount.apply(getSubtotal(),
                customer.discountRate());
    }

    double getCouponDiscount() {
        if (couponApplied) {
            double amountAfterCustomerDiscount =
                    getSubtotal() - getCustomerDiscount();

            return Discount.apply(
                    amountAfterCustomerDiscount, 5);
        }
        return 0;
    }

    double getNetAmount() {
        return getSubtotal()
                - getCustomerDiscount()
                - getCouponDiscount();
    }

    void applyCoupon() {
        if (couponApplied) {
            System.out.println("Coupon already applied!");
        } else if (cart.isEmpty()) {
            System.out.println("Cart is empty!");
        } else {
            couponApplied = true;
            System.out.println("Coupon applied successfully!");
        }
    }

    void viewBill() {
        System.out.println("\n================ CURRENT BILL ================");
        System.out.println("Bill ID: " + billId);
        System.out.println("Customer: " + customer.customerName);

        cart.displayCart();

        double subtotal = getSubtotal();
        double customerDiscount = getCustomerDiscount();
        double couponDiscount = getCouponDiscount();

        System.out.printf("Subtotal: Rs. %.2f%n", subtotal);
        System.out.printf("Customer Discount: Rs. %.2f%n",
                customerDiscount);
        System.out.printf("Coupon Discount: Rs. %.2f%n",
                couponDiscount);
        System.out.printf("Net Amount: Rs. %.2f%n",
                getNetAmount());

        System.out.println("===============================================");
    }

    boolean finalizeBill() {
        // First validate all quantities
        if (!cart.validateStock()) {
            System.out.println("Stock validation failed!");
            System.out.println("Bill remains unchanged.");
            return false;
        }

        // Deduct stock only after validation
        cart.deductStock();

        return true;
    }
}


// ==================== CART CREATION CLASS ====================
class CartCreation {
    String customerName;

    Product[] cartProducts = new Product[3];
    int[] quantities = new int[3];

    int count = 0;

    CartCreation(String customerName) {
        this.customerName = customerName;
    }

    boolean addProduct(Product product, int quantity) {

        if (product == null) {
            System.out.println("Invalid product ID!");
            return false;
        }

        if (quantity <= 0) {
            System.out.println("Quantity must be positive!");
            return false;
        }

        int existingIndex = -1;

        // Check whether product already exists
        for (int i = 0; i < count; i++) {
            if (cartProducts[i].productId == product.productId) {
                existingIndex = i;
                break;
            }
        }

        if (existingIndex != -1) {

            int newQuantity =
                    quantities[existingIndex] + quantity;

            if (newQuantity > product.stock) {
                System.out.println("Requested quantity exceeds stock!");
                return false;
            }

            quantities[existingIndex] = newQuantity;

        } else {

            if (count >= 3) {
                System.out.println("Cart can contain only 3 products!");
                return false;
            }

            if (quantity > product.stock) {
                System.out.println("Insufficient stock!");
                return false;
            }

            cartProducts[count] = product;
            quantities[count] = quantity;
            count++;
        }

        System.out.println("Product added successfully!");
        return true;
    }

    boolean removeProduct(int productId) {

        for (int i = 0; i < count; i++) {

            if (cartProducts[i].productId == productId) {

                for (int j = i; j < count - 1; j++) {
                    cartProducts[j] = cartProducts[j + 1];
                    quantities[j] = quantities[j + 1];
                }

                count--;

                cartProducts[count] = null;
                quantities[count] = 0;

                System.out.println("Product removed successfully!");
                return true;
            }
        }

        System.out.println("Product not found in cart!");
        return false;
    }

    double calculateSubtotal() {

        double subtotal = 0;

        for (int i = 0; i < count; i++) {
            subtotal += cartProducts[i].price * quantities[i];
        }

        return subtotal;
    }

    boolean isEmpty() {
        return count == 0;
    }

    void displayCart() {

        if (isEmpty()) {
            System.out.println("Cart is empty!");
            return;
        }

        System.out.println("\nProduct | Quantity | Price | Total");

        for (int i = 0; i < count; i++) {

            double total =
                    cartProducts[i].price * quantities[i];

            System.out.printf("%s | %d | %.2f | %.2f%n",
                    cartProducts[i].productName,
                    quantities[i],
                    cartProducts[i].price,
                    total);
        }
    }

    boolean validateStock() {

        for (int i = 0; i < count; i++) {

            if (quantities[i] > cartProducts[i].stock) {
                System.out.println(
                        "Insufficient stock for "
                                + cartProducts[i].productName);
                return false;
            }
        }

        return true;
    }

    void deductStock() {

        for (int i = 0; i < count; i++) {
            cartProducts[i].stock -= quantities[i];
        }
    }
}


class Product {

    int productId;
    String productName;
    double price;
    int stock;

    Product(int productId, String productName,
            double price, int stock) {

        this.productId = productId;
        this.productName = productName;
        this.price = price;
        this.stock = stock;
    }

    void stockDisplay() {

        System.out.printf("%d | %s | %.2f | %d%n",
                productId, productName, price, stock);
    }
}


abstract class Customer {

    int customerId;
    String customerName;

    Customer(int customerId, String customerName) {
        this.customerId = customerId;
        this.customerName = customerName;
    }

    abstract double discountRate();

    void displayCustomer() {
        System.out.println("Customer ID: " + customerId);
        System.out.println("Customer Name: " + customerName);
    }
}


class RegularCustomer extends Customer {

    RegularCustomer(int customerId, String customerName) {
        super(customerId, customerName);
    }

    @Override
    double discountRate() {
        return 5;
    }
}


class PremiumCustomer extends Customer {

    PremiumCustomer(int customerId, String customerName) {
        super(customerId, customerName);
    }

    @Override
    double discountRate() {
        return 15;
    }
}


class Discount {

    static double apply(double amount, double rate) {
        return amount * rate / 100;
    }

    static double apply(double amount, double rate,
                        double couponRate) {

        double customerDiscount = apply(amount, rate);

        double remainingAmount = amount - customerDiscount;

        return remainingAmount * couponRate / 100;
                        }
}


interface Receipt {
    void generateReceipt();
}


abstract class Payment implements Receipt {

    double amount;

    Payment(double amount) {
        this.amount = amount;
    }

    abstract double calculateFee();

    abstract String paymentStatus();

    @Override
    public void generateReceipt() {

        System.out.println("\n================ FINAL INVOICE ================");

        System.out.printf("Amount: Rs. %.2f%n", amount);
        System.out.printf("Payment Fee: Rs. %.2f%n",
                calculateFee());

        System.out.printf("Final Payable: Rs. %.2f%n",
                amount + calculateFee());

        System.out.println("Payment: " + paymentStatus());
        System.out.println("================================================");
    }
}


class UPIPayment extends Payment {

    UPIPayment(double amount) {
        super(amount);
    }

    @Override
    double calculateFee() {
        return 0;
    }

    @Override
    String paymentStatus() {
        return "UPI Payment Successful";
    }
}


class CardPayment extends Payment {

    CardPayment(double amount) {
        super(amount);
    }

    @Override
    double calculateFee() {
        return amount * 2 / 100;
    }

    @Override
    String paymentStatus() {
        return "Credit Card Payment Successful";
    }
}


class CashPayment extends Payment {

    CashPayment(double amount) {
        super(amount);
    }

    @Override
    double calculateFee() {
        return 50;
    }

    @Override
    String paymentStatus() {
        return "Collection Pending (Cash on Delivery)";
    }
}


public class Main {

    static Scanner sc = new Scanner(System.in);

    static int billId = 1001;

    // Product catalogue initialized only once
    static Product p1 = new Product(101, "Keyboard", 1200, 5);
    static Product p2 = new Product(102, "Mouse", 600, 10);
    static Product p3 = new Product(103, "Headphones", 2000, 4);

    static Product[] products = {p1, p2, p3};


    static int readInt(String message) {

        while (true) {
            try {
                System.out.print(message);

                int value = Integer.parseInt(sc.nextLine());

                return value;

            } catch (NumberFormatException e) {
                System.out.println("Invalid input! Enter a number.");
            }
        }
    }


    static String readString(String message) {

        System.out.print(message);
        return sc.nextLine();
    }


    static boolean confirm(String message) {

        while (true) {

            String answer = readString(message);

            if (answer.equalsIgnoreCase("y")) {
                return true;
            }

            if (answer.equalsIgnoreCase("n")) {
                return false;
            }

            System.out.println("Enter Y or N only!");
        }
    }


    static int mainMenu() {

        System.out.println("\n========== RETAIL BILLING SYSTEM ==========");
        System.out.println("1. Create New Bill");
        System.out.println("2. Exit");

        int choice;

        do {
            choice = readInt("Enter your choice: ");

            if (choice < 1 || choice > 2) {
                System.out.println("Invalid choice!");
            }

        } while (choice < 1 || choice > 2);

        return choice;
    }


    static Bill billCreation() {

        System.out.println("\n========== CREATE NEW BILL ==========");

        int cid;

        do {
            cid = readInt("Customer ID: ");

            if (cid <= 0) {
                System.out.println("Customer ID must be positive!");
            }

        } while (cid <= 0);

        String cname = readString("Customer Name: ");

        while (cname.trim().isEmpty()) {
            System.out.println("Name cannot be empty!");
            cname = readString("Customer Name: ");
        }

        System.out.println("\nSelect Customer Category");
        System.out.println("1. Regular");
        System.out.println("2. Premium");

        int category;

        do {
            category = readInt("Enter category: ");

            if (category < 1 || category > 2) {
                System.out.println("Invalid category!");
            }

        } while (category < 1 || category > 2);

        Customer customer;

        if (category == 1) {
            customer = new RegularCustomer(cid, cname);
        } else {
            customer = new PremiumCustomer(cid, cname);
        }

        CartCreation cart = new CartCreation(cname);

        Bill bill = new Bill(billId, customer, cart);

        System.out.println("\nBILL CREATED SUCCESSFULLY!");
        System.out.println("Bill ID: " + billId);

        billId++;

        return bill;
    }


    static void viewProducts() {

        System.out.println("\n========== AVAILABLE PRODUCTS ==========");
        System.out.println("Product ID | Product Name | Price | Stock");

        for (Product p : products) {
            p.stockDisplay();
        }
    }


    static Product findProduct(int id) {

        for (Product p : products) {

            if (p.productId == id) {
                return p;
            }
        }

        return null;
    }

    static void addProduct(CartCreation cart) {

        viewProducts();

        int id = readInt("\nEnter Product ID: ");
        int quantity = readInt("Enter Quantity: ");

        Product product = findProduct(id);

        cart.addProduct(product, quantity);
    }


    static void removeProduct(CartCreation cart) {

        cart.displayCart();

        if (cart.isEmpty()) {
            return;
        }

        int id = readInt("Enter Product ID to remove: ");

        cart.removeProduct(id);
    }


    static int billSystem() {

        System.out.println("\n========== BILL MANAGEMENT MENU ==========");
        System.out.println("1. View Available Products");
        System.out.println("2. Add Product to Bill");
        System.out.println("3. Remove Product from Bill");
        System.out.println("4. View Current Bill");
        System.out.println("5. Apply Promotional Coupon");
        System.out.println("6. Checkout and Make Payment");
        System.out.println("7. Cancel Bill");

        int choice;

        do {
            choice = readInt("Enter your choice: ");

            if (choice < 1 || choice > 7) {
                System.out.println("Invalid choice!");
            }

        } while (choice < 1 || choice > 7);

        return choice;
    }

    static boolean checkout(Bill bill) {

        if (bill.cart.isEmpty()) {
            System.out.println("Cannot checkout an empty bill!");
            return false;
        }

        System.out.println("\n========== PAYMENT MENU ==========");
        System.out.println("1. UPI");
        System.out.println("2. Credit Card");
        System.out.println("3. Cash on Delivery");
        System.out.println("4. Return to Bill Menu");

        int choice;

        do {
            choice = readInt("Enter payment choice: ");

            if (choice < 1 || choice > 4) {
                System.out.println("Invalid payment choice!");
            }

        } while (choice < 1 || choice > 4);

        if (choice == 4) {
            return false;
        }

        double amount = bill.getNetAmount();

        Payment payment;

        if (choice == 1) {
            payment = new UPIPayment(amount);
        } else if (choice == 2) {
            payment = new CardPayment(amount);
        } else {
            payment = new CashPayment(amount);
        }

        bill.viewBill();

        System.out.printf("Payment Fee: Rs. %.2f%n",
                payment.calculateFee());

        System.out.printf("Final Payable Amount: Rs. %.2f%n",
                amount + payment.calculateFee());

        if (!confirm("Confirm Checkout? (Y/N): ")) {
            System.out.println("Checkout cancelled. Bill is unchanged.");
            return false;
        }

        if (!bill.finalizeBill()) {
            System.out.println("Checkout failed!");
            return false;
        }

        payment.generateReceipt();

        System.out.println("\nRemaining Stock:");

        viewProducts();

        System.out.println("\nBill closed successfully!");
        System.out.println("Returning to main menu...");

        return true;
    }

    static void processBill(Bill bill) {

        boolean billActive = true;

        while (billActive) {

            int choice = billSystem();

            switch (choice) {

                case 1:
                    viewProducts();
                    break;

                case 2:
                    addProduct(bill.cart);
                    break;

                case 3:
                    removeProduct(bill.cart);
                    break;

                case 4:
                    bill.viewBill();
                    break;

                case 5:
                    bill.applyCoupon();
                    break;

                case 6:
                    boolean completed = checkout(bill);

                    if (completed) {
                        billActive = false;
                    }
                    break;

                case 7:
                    System.out.println("Bill cancelled successfully!");
                    System.out.println("Inventory remains unchanged.");
                    billActive = false;
                    break;

                default:
                    System.out.println("Invalid choice!");
            }
        }
    }

    public static void main(String[] args) {

        System.out.println(
                "========== RETAIL BILLING SYSTEM ==========");

        boolean running = true;

        while (running) {

            int choice = mainMenu();

            switch (choice) {

                case 1:

                    Bill bill = billCreation();

                    processBill(bill);

                    break;

                case 2:

                    System.out.println("Thank you for using our system!");
                    running = false;

                    break;
            }
        }

        sc.close();
    }
}

