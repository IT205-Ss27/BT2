from abc import ABC, abstractmethod


# =====================================
# ABSTRACT BASE CLASS
# =====================================
class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        self.product_code = product_code
        self.product_name = product_name
        self.__stock_quantity = 0

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    @property
    def product_name(self):
        return self.__product_name

    @product_name.setter
    def product_name(self, name):
        self.__product_name = " ".join(name.strip().upper().split())

    def _get_stock(self):
        return self.__stock_quantity

    def _set_stock(self, quantity):
        self.__stock_quantity = quantity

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
            len(product_code) == 10
            and product_code[0].isalpha()
            and product_code[1:].isalnum()
        )

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


# =====================================
# COLD STORAGE PRODUCT
# =====================================
class ColdStorageProduct(BaseProduct):

    def __init__(self, code, name, required_temperature):
        super().__init__(code, name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self._set_stock(self.stock_quantity + quantity)

    def export_stock(self, quantity):

        loss = quantity * 0.05
        total = quantity + loss

        if total > self.stock_quantity:
            raise ValueError("Không đủ tồn kho!")

        self._set_stock(self.stock_quantity - total)

        return loss

    def apply_cooling_cost(self):
        return self.stock_quantity * 3000


# =====================================
# HAZARDOUS PRODUCT
# =====================================
class HazardousProduct(BaseProduct):

    def __init__(self, code, name, max_safety_limit):
        super().__init__(code, name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):

        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(
                f"Vượt quá giới hạn an toàn ({self.max_safety_limit})"
            )

        self._set_stock(self.stock_quantity + quantity)

    def export_stock(self, quantity):

        if quantity > self.stock_quantity:
            raise ValueError("Không đủ tồn kho!")

        self._set_stock(self.stock_quantity - quantity)


# =====================================
# HYBRID PREMIUM PRODUCT
# =====================================
class HybridPremiumProduct(
    ColdStorageProduct,
    HazardousProduct
):

    def __init__(
            self,
            code,
            name,
            required_temperature,
            max_safety_limit
    ):

        BaseProduct.__init__(self, code, name)

        self.required_temperature = required_temperature
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):

        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(
                f"Vượt quá giới hạn an toàn ({self.max_safety_limit})"
            )

        self._set_stock(self.stock_quantity + quantity)


# =====================================
# DUCK TYPING
# =====================================
class FedExCarrier:

    def ship_package(self, product, quantity):
        print(
            f"[FedEx] Đang tiếp nhận mã "
            f"{product.product_code}"
        )


class DHLCarrier:

    def ship_package(self, product, quantity):
        print(
            f"[DHL] Đang tiếp nhận mã "
            f"{product.product_code}"
        )


def dispatch_to_carrier(
        carrier_agent,
        product,
        quantity
):

    try:

        carrier_agent.ship_package(
            product,
            quantity
        )

        product.export_stock(quantity)

        print(
            f"Đã bàn giao {quantity} đơn vị."
        )

        print(
            f"Tồn kho còn lại: "
            f"{product.stock_quantity}"
        )

    except AttributeError:
        print(
            "Đơn vị vận chuyển không hợp lệ "
            "hoặc chưa ký kết hợp đồng kỹ thuật."
        )

    except Exception as e:
        print("Lỗi:", e)


# =====================================
# MENU
# =====================================
products = []
current_product = None

while True:

    print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
    print("1. Đăng ký sản phẩm")
    print("2. Xem thông tin & MRO")
    print("3. Nhập / Xuất kho")
    print("4. Tính chi phí làm lạnh")
    print("5. Overloading")
    print("6. Vận chuyển")
    print("7. Thoát")

    choice = input("Chọn: ")

    # ===============================
    # 1
    # ===============================
    if choice == "1":

        print("\n1. Cold Storage")
        print("2. Hazardous")
        print("3. Hybrid Premium")

        p_type = input("Loại: ")

        code = input(
            "Nhập mã sản phẩm 10 ký tự: "
        )

        if not BaseProduct.validate_product_code(code):
            print("Mã sản phẩm không hợp lệ!")
            continue

        name = input("Tên sản phẩm: ")

        try:

            if p_type == "1":

                temp = float(
                    input("Nhiệt độ: ")
                )

                product = ColdStorageProduct(
                    code,
                    name,
                    temp
                )

            elif p_type == "2":

                limit = int(
                    input("Giới hạn an toàn: ")
                )

                product = HazardousProduct(
                    code,
                    name,
                    limit
                )

            elif p_type == "3":

                temp = float(
                    input("Nhiệt độ: ")
                )

                limit = int(
                    input("Giới hạn an toàn: ")
                )

                product = HybridPremiumProduct(
                    code,
                    name,
                    temp,
                    limit
                )

            else:
                print("Không hợp lệ!")
                continue

            products.append(product)
            current_product = product

            print("Đăng ký thành công!")
            print(
                "Tên:",
                product.product_name
            )

        except Exception as e:
            print("Lỗi:", e)

    # ===============================
    # 2
    # ===============================
    elif choice == "2":

        if current_product is None:
            print("Chưa có sản phẩm!")
            continue

        print("\n--- THÔNG TIN ---")
        print(
            "Loại:",
            type(current_product).__name__
        )

        print(
            "Kho:",
            current_product.warehouse_name
        )

        print(
            "Mã:",
            current_product.product_code
        )

        print(
            "Tên:",
            current_product.product_name
        )

        print(
            "Tồn kho:",
            current_product.stock_quantity
        )

        if hasattr(
                current_product,
                "required_temperature"
        ):
            print(
                "Nhiệt độ:",
                current_product.required_temperature
            )

        if hasattr(
                current_product,
                "max_safety_limit"
        ):
            print(
                "Giới hạn:",
                current_product.max_safety_limit
            )

        print("\nMRO:")
        for cls in type(current_product).mro():
            print(cls.__name__)

    # ===============================
    # 3
    # ===============================
    elif choice == "3":

        if current_product is None:
            print("Chưa có sản phẩm!")
            continue

        print("1. Nhập kho")
        print("2. Xuất kho")

        action = input("Chọn: ")

        try:

            qty = float(
                input("Số lượng: ")
            )

            if action == "1":

                current_product.import_stock(qty)

                print("Nhập kho thành công!")

            elif action == "2":

                result = current_product.export_stock(
                    qty
                )

                print("Xuất kho thành công!")

                if result:
                    print(
                        f"Hao hụt: {result}"
                    )

            print(
                "Tồn kho:",
                current_product.stock_quantity
            )

        except Exception as e:
            print("Lỗi:", e)

    # ===============================
    # 4
    # ===============================
    elif choice == "4":

        if isinstance(
                current_product,
                (ColdStorageProduct,
                 HybridPremiumProduct)
        ):

            cost = current_product.apply_cooling_cost()

            print(
                f"Chi phí làm lạnh: "
                f"{cost:,.0f} VND"
            )

        else:
            print(
                "Không hỗ trợ "
                "tính năng này!"
            )

    # ===============================
    # 5
    # ===============================
    elif choice == "5":

        if len(products) < 2:
            print(
                "Cần ít nhất 2 sản phẩm!"
            )
            continue

        for i, p in enumerate(products):
            print(
                f"{i+1}. "
                f"{p.product_name}"
            )

        idx = int(
            input("Chọn sản phẩm: ")
        ) - 1

        if idx < 0 or idx >= len(products):
            continue

        other = products[idx]

        if other == current_product:
            continue

        print(
            "A < B:",
            current_product < other
        )

        print(
            "Tổng tồn kho:",
            current_product + other
        )

    # ===============================
    # 6
    # ===============================
    elif choice == "6":

        if current_product is None:
            print("Chưa có sản phẩm!")
            continue

        print("1. FedEx")
        print("2. DHL")

        carrier = input("Chọn: ")

        qty = float(
            input("Số lượng bàn giao: ")
        )

        if carrier == "1":
            agent = FedExCarrier()

        elif carrier == "2":
            agent = DHLCarrier()

        else:
            agent = object()

        dispatch_to_carrier(
            agent,
            current_product,
            qty
        )

    # ===============================
    # 7
    # ===============================
    elif choice == "7":
        print("Tạm biệt!")
        break

    else:
        print("Lựa chọn không hợp lệ!")