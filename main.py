from abc import ABC, abstractmethod


class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        if not self.validate_product_code(product_code):
            raise ValueError(
                "Mã sản phẩm không hợp lệ! Phải bắt đầu bằng chữ và gồm đúng 10 ký tự."
            )

        self.product_code = product_code
        self.product_name = product_name
        self.__stock_quantity = 0

    @property
    def product_name(self):
        return self.__product_name

    @product_name.setter
    def product_name(self, value):
        self.__product_name = " ".join(value.strip().upper().split())

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _change_stock(self, quantity):
        self.__stock_quantity += quantity

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented

        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented

        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return (
            isinstance(product_code, str)
            and len(product_code) == 10
            and product_code[0].isalpha()
        )

    @classmethod
    def update_warehouse_name(cls, new_name):
        BaseProduct.warehouse_name = new_name

    def show_basic_info(self):
        print(f"Chuỗi kho: {self.warehouse_name}")
        print(f"Mã sản phẩm: {self.product_code}")
        print(f"Tên sản phẩm: {self.product_name}")
        print(f"Số lượng tồn kho: {self.stock_quantity:g} đơn vị")


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature):
        super().__init__(product_code, product_name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0.")

        self._change_stock(quantity)

    def export_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng xuất phải lớn hơn 0.")

        loss_quantity = quantity * 0.05
        total_quantity = quantity + loss_quantity

        if total_quantity > self.stock_quantity:
            raise ValueError("Số lượng tồn kho không đủ để xuất hàng và bù hao hụt.")

        self._change_stock(-total_quantity)

        return loss_quantity, total_quantity

    def apply_cooling_cost(self):
        return self.stock_quantity * self.base_storage_fee


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit):
        super().__init__(product_code, product_name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0.")

        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(
                "Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn "
                f"cho phép (Tối đa: {self.max_safety_limit:g})."
            )

        self._change_stock(quantity)

    def export_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng xuất phải lớn hơn 0.")

        if quantity > self.stock_quantity:
            raise ValueError("Số lượng tồn kho không đủ để xuất hàng.")

        self._change_stock(-quantity)

        return 0, quantity


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(
        self,
        product_code,
        product_name,
        required_temperature,
        max_safety_limit
    ):
        BaseProduct.__init__(self, product_code, product_name)
        self.required_temperature = required_temperature
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0.")

        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(
                "Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn "
                f"cho phép (Tối đa: {self.max_safety_limit:g})."
            )

        self._change_stock(quantity)

    def export_stock(self, quantity):
        return ColdStorageProduct.export_stock(self, quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        print(
            f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm "
            f"{product.product_code}..."
        )

        product.export_stock(quantity)


class DHLCarrier:
    def ship_package(self, product, quantity):
        print(
            f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm "
            f"{product.product_code}..."
        )

        product.export_stock(quantity)


def dispatch_to_carrier(carrier_agent, product, quantity):
    try:
        carrier_agent.ship_package(product, quantity)

        print("Xác thực đối tác bằng Duck Typing thành công!")
        print(
            f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: "
            f"{quantity:g} đơn vị."
        )
        print(
            f"Số lượng tồn kho cập nhật: "
            f"{product.stock_quantity:g} đơn vị."
        )

    except AttributeError:
        print(
            "Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật."
        )

    except ValueError as error:
        print(f"Điều phối thất bại: {error}")


def choose_current_product(products):
    if len(products) == 0:
        print("Hệ thống chưa có sản phẩm. Vui lòng đăng ký sản phẩm trước.")
        return None

    print("\n--- DANH SÁCH SẢN PHẨM ---")

    for index, product in enumerate(products, start=1):
        print(
            f"{index}. {product.product_code} - "
            f"{product.product_name} - "
            f"{product.stock_quantity:g} đơn vị"
        )

    try:
        choice = int(input("Chọn sản phẩm: "))

        if choice < 1 or choice > len(products):
            print("Lựa chọn không hợp lệ.")
            return None

        return products[choice - 1]

    except ValueError:
        print("Vui lòng nhập số.")
        return None


def create_product(products):
    print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
    print("1. Cold Storage Product (Hàng Đông Lạnh)")
    print("2. Hazardous Product (Hàng Nguy Hiểm)")
    print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")

    product_type = input("Chọn loại sản phẩm (1-3): ")

    try:
        product_code = input("Nhập mã sản phẩm 10 ký tự: ")
        product_name = input("Nhập tên sản phẩm: ")

        if product_type == "1":
            required_temperature = float(
                input("Nhập nhiệt độ bảo quản yêu cầu (độ C): ")
            )

            product = ColdStorageProduct(
                product_code,
                product_name,
                required_temperature
            )

            products.append(product)

            print("Đăng ký sản phẩm Đông Lạnh thành công!")
            print(f"Tên sản phẩm: {product.product_name}")

            return product

        if product_type == "2":
            max_safety_limit = float(
                input("Nhập hạn mức an toàn tối đa: ")
            )

            product = HazardousProduct(
                product_code,
                product_name,
                max_safety_limit
            )

            products.append(product)

            print("Đăng ký sản phẩm Nguy Hiểm thành công!")
            print(f"Tên sản phẩm: {product.product_name}")

            return product

        if product_type == "3":
            required_temperature = float(
                input("Nhập nhiệt độ bảo quản yêu cầu (độ C): ")
            )

            max_safety_limit = float(
                input("Nhập hạn mức an toàn tối đa: ")
            )

            product = HybridPremiumProduct(
                product_code,
                product_name,
                required_temperature,
                max_safety_limit
            )

            products.append(product)

            print("Đăng ký sản phẩm Hybrid Premium thành công!")
            print(f"Tên sản phẩm: {product.product_name}")

            return product

        print("Loại sản phẩm không hợp lệ.")
        return None

    except ValueError as error:
        print(f"Lỗi: {error}")
        return None


def show_product_info(current_product):
    if current_product is None:
        print(
            "Hệ thống chưa có thông tin sản phẩm. "
            "Vui lòng đăng ký sản phẩm ở Chức năng 1 trước."
        )
        return

    print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
    print(f"Loại sản phẩm: {type(current_product).__name__}")

    current_product.show_basic_info()

    if isinstance(current_product, ColdStorageProduct):
        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature:g} độ C")

    if isinstance(current_product, HazardousProduct):
        print(
            f"Hạn mức an toàn tối đa: "
            f"{current_product.max_safety_limit:g} đơn vị"
        )

    print("\n--- MRO (METHOD RESOLUTION ORDER) ---")

    for class_item in type(current_product).mro():
        print(class_item.__name__)


def stock_transaction(current_product):
    if current_product is None:
        print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
        return

    print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
    print("1. Nhập kho")
    print("2. Xuất kho")

    transaction_type = input("Chọn giao dịch (1-2): ")

    try:
        quantity = float(
            input("Nhập số lượng: ").replace(",", "")
        )

        if transaction_type == "1":
            current_product.import_stock(quantity)

            print("Nhập kho thành công!")
            print(
                f"Số lượng tồn kho mới: "
                f"{current_product.stock_quantity:g} đơn vị"
            )

        elif transaction_type == "2":
            loss_quantity, total_quantity = current_product.export_stock(quantity)

            print("Xuất kho thành công!")
            print(f"Số lượng yêu cầu: {quantity:g} đơn vị")

            if isinstance(current_product, ColdStorageProduct):
                print(
                    f"Số lượng hao hụt bảo quản (5%): "
                    f"{loss_quantity:g} đơn vị"
                )
                print(
                    f"Tổng số lượng khấu trừ trong kho: "
                    f"{total_quantity:g} đơn vị"
                )

            print(
                f"Số lượng tồn kho còn lại: "
                f"{current_product.stock_quantity:g} đơn vị"
            )

        else:
            print("Lựa chọn không hợp lệ.")

    except ValueError as error:
        print(f"Giao dịch thất bại! {error}")


def calculate_cooling_cost(current_product):
    if current_product is None:
        print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
        return

    if not isinstance(current_product, ColdStorageProduct):
        print("Sản phẩm này không hỗ trợ tính phí bảo quản đông lạnh.")
        return

    cooling_cost = current_product.apply_cooling_cost()

    print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
    print(
        f"Số lượng tồn kho hiện tại: "
        f"{current_product.stock_quantity:g} đơn vị"
    )
    print(
        f"Nhiệt độ yêu cầu: "
        f"{current_product.required_temperature:g} độ C"
    )
    print(
        f"Chi phí làm lạnh phát sinh trong ngày: "
        f"+{cooling_cost:,.0f} VND"
    )


def compare_products(products, current_product):
    if current_product is None:
        print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
        return

    if len(products) < 2:
        print("Cần ít nhất 2 sản phẩm để so sánh.")
        return

    print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO ---")

    for product in products:
        if product != current_product:
            print(
                f"{product.product_code} - "
                f"{product.product_name} - "
                f"{product.stock_quantity:g} đơn vị"
            )

    product_code = input("Nhập mã sản phẩm đối ứng: ")

    other_product = None

    for product in products:
        if product.product_code == product_code:
            other_product = product
            break

    if other_product is None:
        print("Không tìm thấy sản phẩm.")
        return

    if other_product == current_product:
        print("Không thể so sánh với chính sản phẩm hiện tại.")
        return

    print(
        f"\nSản phẩm A: {current_product.product_name} "
        f"(Tồn kho: {current_product.stock_quantity:g} đơn vị)"
    )
    print(
        f"Sản phẩm B: {other_product.product_name} "
        f"(Tồn kho: {other_product.stock_quantity:g} đơn vị)"
    )

    if current_product < other_product:
        print(
            "[Kết quả So sánh (__lt__)]: "
            "Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B."
        )
    else:
        print(
            "[Kết quả So sánh (__lt__)]: "
            "Tồn kho sản phẩm A KHÔNG ÍT HƠN tồn kho sản phẩm B."
        )

    total_stock = current_product + other_product

    print(
        f"[Kết quả Tổng hợp (__add__)]: "
        f"Tổng số lượng tồn kho của cả 2 mã sản phẩm là: "
        f"{total_stock:g} đơn vị."
    )


def shipping_menu(current_product):
    if current_product is None:
        print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
        return

    print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
    print("1. Vận chuyển qua đối tác FedEx")
    print("2. Vận chuyển qua đối tác DHL")

    choice = input("Chọn đối tác vận chuyển (1-2): ")

    try:
        quantity = float(
            input("Nhập số lượng hàng hóa bàn giao: ").replace(",", "")
        )

        if choice == "1":
            carrier_agent = FedExCarrier()

        elif choice == "2":
            carrier_agent = DHLCarrier()

        else:
            print("Đối tác vận chuyển không hợp lệ.")
            return

        dispatch_to_carrier(carrier_agent, current_product, quantity)

    except ValueError:
        print("Số lượng không hợp lệ.")


def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới")
        print("2. Xem thông tin & Kiểm tra MRO")
        print("3. Giao dịch Nhập / Xuất kho")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí")
        print("5. Gộp lô hàng & So sánh tồn kho")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba")
        print("7. Thoát chương trình")
        print("==========================================")

        choice = input("Chọn chức năng (1-7): ")

        if choice == "1":
            new_product = create_product(products)

            if new_product is not None:
                current_product = new_product

        elif choice == "2":
            if current_product is None and len(products) > 0:
                current_product = choose_current_product(products)

            show_product_info(current_product)

        elif choice == "3":
            if current_product is None and len(products) > 0:
                current_product = choose_current_product(products)

            stock_transaction(current_product)

        elif choice == "4":
            calculate_cooling_cost(current_product)

        elif choice == "5":
            compare_products(products, current_product)

        elif choice == "6":
            shipping_menu(current_product)

        elif choice == "7":
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break

        else:
            print("Chức năng không hợp lệ. Vui lòng chọn từ 1 đến 7.")


if __name__ == "__main__":
    main()