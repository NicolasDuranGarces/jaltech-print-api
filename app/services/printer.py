"""
Printer service for controlling thermal printer and cash drawer.
"""
import usb.core
import usb.util
import base64
import logging
from io import BytesIO
from datetime import datetime
from typing import Optional

from escpos.printer import Usb

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

logger = logging.getLogger(__name__)


class PrinterService:
    """Service for managing USB thermal printer."""

    # Default values for generic POS 58mm printers
    DEFAULT_VENDOR_ID = 0x0416
    DEFAULT_PRODUCT_ID = 0x5011

    # Paper width in characters (32 for 58mm, 48 for 80mm)
    PAPER_WIDTH = 32
    # Paper width in pixels (384 for 58mm)
    PAPER_WIDTH_PX = 384

    def __init__(
        self,
        vendor_id: Optional[int] = None,
        product_id: Optional[int] = None,
        in_ep: int = 0x81,
        out_ep: int = 0x03
    ):
        self.vendor_id = vendor_id or self.DEFAULT_VENDOR_ID
        self.product_id = product_id or self.DEFAULT_PRODUCT_ID
        self.in_ep = in_ep
        self.out_ep = out_ep
        self.printer: Optional[Usb] = None

    # =========================================================================
    # Connection Management
    # =========================================================================

    def connect(self) -> bool:
        """Connect to USB printer."""
        try:
            self.printer = Usb(
                self.vendor_id,
                self.product_id,
                in_ep=self.in_ep,
                out_ep=self.out_ep
            )
            logger.info(f"Connected to printer {hex(self.vendor_id)}:{hex(self.product_id)}")
            return True
        except Exception as e:
            logger.error(f"Error connecting to printer: {e}")
            return False

    def disconnect(self):
        """Disconnect printer."""
        if self.printer:
            try:
                self.printer.close()
            except Exception:
                pass
            self.printer = None

    def is_connected(self) -> bool:
        """Check if printer is connected."""
        return self.printer is not None

    def reset(self) -> bool:
        """Reset printer to default state."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            self.printer._raw(b'\x1b\x40')  # ESC @ - Initialize printer
            logger.info("Printer reset")
            return True
        except Exception as e:
            logger.error(f"Error resetting printer: {e}")
            return False

    # =========================================================================
    # Style Management
    # =========================================================================

    def _apply_style(self, style: Optional[dict] = None):
        """Apply text styles."""
        if not self.printer or not style:
            return

        # Alignment
        align = style.get('align', 'left')
        self.printer.set(align=align)

        # Bold
        bold = style.get('bold', False)
        self.printer.set(bold=bold)

        # Underline
        underline = style.get('underline', False)
        if underline:
            self.printer._raw(b'\x1b\x2d\x01')  # ESC - 1
        else:
            self.printer._raw(b'\x1b\x2d\x00')  # ESC - 0

        # Double strike
        double_strike = style.get('double_strike', False)
        if double_strike:
            self.printer._raw(b'\x1b\x47\x01')  # ESC G 1
        else:
            self.printer._raw(b'\x1b\x47\x00')  # ESC G 0

        # Inverted (white on black)
        inverted = style.get('inverted', False)
        if inverted:
            self.printer._raw(b'\x1d\x42\x01')  # GS B 1
        else:
            self.printer._raw(b'\x1d\x42\x00')  # GS B 0

        # Text size
        size = style.get('size', 'normal')
        if size == 'double_height':
            self.printer._raw(b'\x1d\x21\x01')  # GS ! 1
        elif size == 'double_width':
            self.printer._raw(b'\x1d\x21\x10')  # GS ! 16
        elif size == 'double':
            self.printer._raw(b'\x1d\x21\x11')  # GS ! 17
        else:  # normal
            self.printer._raw(b'\x1d\x21\x00')  # GS ! 0

        # Font
        font = style.get('font', 'a')
        if font == 'b':
            self.printer._raw(b'\x1b\x4d\x01')  # ESC M 1
        else:
            self.printer._raw(b'\x1b\x4d\x00')  # ESC M 0

    def _reset_style(self):
        """Reset styles to default."""
        if not self.printer:
            return

        self.printer.set(align='left', bold=False)
        self.printer._raw(b'\x1b\x2d\x00')  # No underline
        self.printer._raw(b'\x1b\x47\x00')  # No double strike
        self.printer._raw(b'\x1d\x42\x00')  # No invert
        self.printer._raw(b'\x1d\x21\x00')  # Normal size
        self.printer._raw(b'\x1b\x4d\x00')  # Font A

    # =========================================================================
    # Text Printing
    # =========================================================================

    def print_text(
        self,
        text: str,
        cut: bool = True,
        style: Optional[dict] = None,
        feed_before: int = 0,
        feed_after: int = 0
    ) -> bool:
        """Print text with style options."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            if feed_before > 0:
                self.printer.text("\n" * feed_before)

            if style:
                self._apply_style(style)

            self.printer.text(text + "\n")
            self._reset_style()

            if feed_after > 0:
                self.printer.text("\n" * feed_after)

            if cut:
                self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing: {e}")
            self.disconnect()
            return False

    def print_line(
        self,
        char: str = '-',
        width: int = 32,
        bold: bool = False,
        cut: bool = False
    ) -> bool:
        """Print decorative line."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            self.printer.set(bold=bold)
            self.printer.text(char * width + "\n")
            self.printer.set(bold=False)

            if cut:
                self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing line: {e}")
            return False

    def feed_paper(self, lines: int = 3) -> bool:
        """Feed paper."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            self.printer.text("\n" * lines)
            return True
        except Exception as e:
            logger.error(f"Error feeding paper: {e}")
            return False

    # =========================================================================
    # Receipt Printing
    # =========================================================================

    def print_receipt(
        self,
        header: str,
        items: list[dict],
        footer: str = "",
        cut: bool = True,
        subheader: Optional[str] = None,
        style: Optional[dict] = None,
        order_number: Optional[str] = None,
        table_number: Optional[str] = None,
        customer_name: Optional[str] = None,
        cashier_name: Optional[str] = None,
        payment_method: Optional[str] = None,
        amount_paid: Optional[float] = None,
        change_due: Optional[float] = None,
        tax_rate: Optional[float] = None,
        discount_percent: Optional[float] = None,
        discount_amount: Optional[float] = None,
        notes: Optional[str] = None,
        barcode: Optional[str] = None,
        qr_code: Optional[str] = None
    ) -> bool:
        """Print a full receipt with all options."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            s = style or {}
            sep_char = s.get('separator_char', '-')
            sep_width = s.get('separator_width', self.PAPER_WIDTH)
            currency = s.get('currency_symbol', '$')
            show_item_num = s.get('show_item_number', False)
            show_subtotal = s.get('show_subtotal', False)
            show_date = s.get('show_date', False)
            show_time = s.get('show_time', False)
            date_fmt = s.get('date_format', '%d/%m/%Y')
            time_fmt = s.get('time_format', '%H:%M:%S')

            # Header
            header_align = s.get('header_align', 'center')
            header_bold = s.get('header_bold', True)
            header_size = s.get('header_size', 'normal')

            self._apply_style({
                'align': header_align,
                'bold': header_bold,
                'size': header_size
            })
            self.printer.text(header + "\n")

            if subheader:
                self._apply_style({'align': header_align, 'bold': False, 'size': 'normal'})
                self.printer.text(subheader + "\n")

            self._reset_style()

            # Date and time
            if show_date or show_time:
                now = datetime.now()
                date_time_str = ""
                if show_date:
                    date_time_str += now.strftime(date_fmt)
                if show_time:
                    if date_time_str:
                        date_time_str += " "
                    date_time_str += now.strftime(time_fmt)
                self.printer.set(align='center')
                self.printer.text(date_time_str + "\n")

            # Order / table number
            if order_number or table_number:
                self.printer.set(align='center')
                info_line = ""
                if order_number:
                    info_line += f"Orden: {order_number}"
                if table_number:
                    if info_line:
                        info_line += "  "
                    info_line += f"Mesa: {table_number}"
                self.printer.text(info_line + "\n")

            # Cashier / Customer
            if cashier_name or customer_name:
                self.printer.set(align='left')
                if cashier_name:
                    self.printer.text(f"Cajero: {cashier_name}\n")
                if customer_name:
                    self.printer.text(f"Cliente: {customer_name}\n")

            # Separator
            self.printer.set(align='left')
            self.printer.text(sep_char * sep_width + "\n")

            # Items
            items_align = s.get('items_align', 'left')
            subtotal = 0

            for idx, item in enumerate(items, 1):
                nombre = item.get('nombre', '')[:20]
                cantidad = item.get('cantidad', 1)
                precio = item.get('precio', 0)
                total = item.get('total', cantidad * precio)
                item_bold = item.get('bold', False)
                show_unit = item.get('show_unit_price', True)
                subtotal += total

                self.printer.set(align=items_align, bold=item_bold)
                if show_item_num:
                    self.printer.text(f"{idx}. {nombre} x{cantidad}\n")
                else:
                    self.printer.text(f"{nombre} x{cantidad}\n")

                self.printer.set(align='right', bold=False)
                if show_unit and cantidad > 1:
                    self.printer.text(f"@ {currency}{precio:,.0f}\n")
                self.printer.text(f"{currency}{total:,.0f}\n")

            total_general = subtotal

            # Separator
            self.printer.set(align='left', bold=False)
            self.printer.text(sep_char * sep_width + "\n")

            # Subtotal
            if show_subtotal or discount_percent or discount_amount or tax_rate:
                self.printer.set(align='right')
                self.printer.text(f"Subtotal: {currency}{subtotal:,.0f}\n")

            # Discount
            if discount_percent:
                discount = subtotal * (discount_percent / 100)
                total_general -= discount
                self.printer.text(f"Descuento ({discount_percent}%): -{currency}{discount:,.0f}\n")
            elif discount_amount:
                total_general -= discount_amount
                self.printer.text(f"Descuento: -{currency}{discount_amount:,.0f}\n")

            # Tax
            if tax_rate:
                tax = total_general * (tax_rate / 100)
                total_general += tax
                self.printer.text(f"IVA ({tax_rate}%): {currency}{tax:,.0f}\n")

            # Total
            total_bold = s.get('total_bold', True)
            total_size = s.get('total_size', 'normal')
            self._apply_style({
                'align': 'right',
                'bold': total_bold,
                'size': total_size
            })
            self.printer.text(f"TOTAL: {currency}{total_general:,.0f}\n")
            self._reset_style()

            # Payment method and change
            if payment_method:
                self.printer.set(align='right')
                self.printer.text(f"Pago: {payment_method}\n")

            if amount_paid:
                self.printer.text(f"Recibido: {currency}{amount_paid:,.0f}\n")
                if change_due is None and amount_paid >= total_general:
                    change_due = amount_paid - total_general
                if change_due is not None:
                    self.printer.text(f"Cambio: {currency}{change_due:,.0f}\n")

            # Notes
            if notes:
                self.printer.set(align='left')
                self.printer.text(sep_char * sep_width + "\n")
                self.printer.text(f"Notas: {notes}\n")

            # Footer
            if footer:
                footer_align = s.get('footer_align', 'center')
                footer_bold = s.get('footer_bold', False)
                self._apply_style({'align': footer_align, 'bold': footer_bold})
                self.printer.text("\n" + footer + "\n")
                self._reset_style()

            # Barcode
            if barcode:
                self.printer.text("\n")
                self._print_barcode_internal(barcode, 'CODE128', 50, 2, 'below', 'center')

            # QR Code
            if qr_code:
                self.printer.text("\n")
                self._print_qr_internal(qr_code, 6, 'M', 'center')

            self.printer.text("\n\n")

            if cut:
                self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing receipt: {e}")
            self.disconnect()
            return False

    def print_dostintos_receipt(
        self,
        items: list[dict],
        order_number: str,
        nit: str = "123456789",
        address: str = "Cl. 16 Nte. #14-40, Armenia, Quindio",
        logo_path: str = "sources/logo.jpeg",
        cut: bool = True,
        open_cash_drawer: bool = False
    ) -> bool:
        """
        Print Dos Tintos style receipt.

        Format:
        - Logo at top
        - Centered address and NIT
        - Date and time
        - Order number
        - Items with format: QTY NAME ... $PRICE
        - Total
        """
        if not self.printer:
            if not self.connect():
                return False

        try:
            # 1. Print logo
            if logo_path and PIL_AVAILABLE:
                try:
                    image = Image.open(logo_path)
                    if image.mode != '1':
                        image = image.convert('L')
                    if image.width > self.PAPER_WIDTH_PX:
                        ratio = self.PAPER_WIDTH_PX / image.width
                        new_height = int(image.height * ratio)
                        image = image.resize((self.PAPER_WIDTH_PX, new_height), Image.Resampling.LANCZOS)
                    image = image.convert('1')
                    self.printer.set(align='center')
                    self.printer.image(image, impl='bitImageColumn')
                    self.printer.text("\n")
                except Exception as e:
                    logger.warning(f"Could not print logo: {e}")
                    # Fallback: print text
                    self._apply_style({'align': 'center', 'bold': True, 'size': 'double'})
                    self.printer.text('"DOS/TINTOS"\n')
                    self._reset_style()
                    self.printer.set(align='center')
                    self.printer.text("Cafe de espacialidad\n")

            # 2. Address
            self.printer.set(align='center')
            self.printer.text(f"{address}\n")

            # 3. NIT
            self.printer.text(f"NIT: {nit}\n")

            # 4. Date and time
            now = datetime.now()
            hora = now.strftime("%I:%M %p")
            fecha = now.strftime("%d/%m/%Y")
            self.printer.text(f"FECHA: {fecha}  HORA: {hora}\n")

            # 5. Order number
            self.printer.text(f"ORDEN #{order_number}\n")
            self.printer.text("\n")

            # 6. Items
            total = 0
            for item in items:
                nombre = item.get('nombre', '').upper()
                cantidad = item.get('cantidad', 1)
                precio = item.get('precio', 0)
                item_total = item.get('total', cantidad * precio)
                total += item_total

                # Format price with dots as thousand separator
                precio_str = f"${item_total:,.0f}".replace(",", ".")

                # Create line with format: "QTY NAME ... $PRICE"
                prefix = f"{cantidad} {nombre}"

                # Calculate space for dots
                available_space = self.PAPER_WIDTH - len(prefix) - len(precio_str) - 1

                if available_space > 2:
                    dots = " " + "." * (available_space - 1)
                else:
                    dots = " "

                self.printer.set(align='left')
                self.printer.text(f"{prefix}{dots}{precio_str}\n")

            # 7. Separator
            self.printer.text("-" * self.PAPER_WIDTH + "\n")

            # 8. Total
            total_str = f"${total:,.0f}".replace(",", ".")
            total_label = "TOTAL"
            available_space = self.PAPER_WIDTH - len(total_label) - len(total_str) - 1
            dots = " " + "." * (available_space - 1) if available_space > 2 else " "

            self._apply_style({'bold': True})
            self.printer.text(f"{total_label}{dots}{total_str}\n")
            self._reset_style()

            self.printer.text("\n\n")

            if cut:
                self.printer.cut()

            if open_cash_drawer:
                self.open_cash_drawer()

            return True

        except Exception as e:
            logger.error(f"Error printing Dos Tintos receipt: {e}")
            self.disconnect()
            return False

    # =========================================================================
    # Cash Drawer
    # =========================================================================

    def open_cash_drawer(
        self,
        pin: int = 2,
        on_time: int = 25,
        off_time: int = 250
    ) -> bool:
        """
        Open cash drawer.
        pin: 2 or 5 (RJ11 connector)
        on_time: pulse ON time (ms * 2)
        off_time: pulse OFF time (ms * 2)
        """
        if not self.printer:
            if not self.connect():
                return False

        try:
            # ESC/POS command: ESC p m t1 t2
            pin_byte = 0x00 if pin == 2 else 0x01
            cmd = bytes([0x1b, 0x70, pin_byte, on_time, off_time])
            self.printer._raw(cmd)
            logger.info(f"Cash drawer open command sent (pin {pin})")
            return True
        except Exception as e:
            logger.error(f"Error opening cash drawer: {e}")
            self.disconnect()
            return False

    # =========================================================================
    # Barcode Printing
    # =========================================================================

    def _print_barcode_internal(
        self,
        data: str,
        barcode_type: str,
        height: int,
        width: int,
        text_position: str,
        align: str
    ):
        """Internal method for printing barcode."""
        if not self.printer:
            return

        self.printer.set(align=align)

        # Text position
        pos_map = {'none': 0, 'above': 1, 'below': 2, 'both': 3}
        pos = pos_map.get(text_position, 2)
        self.printer._raw(bytes([0x1d, 0x48, pos]))  # GS H

        # Height
        self.printer._raw(bytes([0x1d, 0x68, height]))  # GS h

        # Width
        self.printer._raw(bytes([0x1d, 0x77, width]))  # GS w

        # Barcode type and print
        type_map = {
            'UPC-A': 0, 'UPC-E': 1, 'EAN13': 2, 'EAN8': 3,
            'CODE39': 4, 'ITF': 5, 'CODABAR': 6,
            'CODE93': 72, 'CODE128': 73
        }
        bc_type = type_map.get(barcode_type, 73)

        if bc_type >= 65:  # CODE93, CODE128
            self.printer._raw(bytes([0x1d, 0x6b, bc_type, len(data)]) + data.encode())
        else:
            self.printer._raw(bytes([0x1d, 0x6b, bc_type]) + data.encode() + b'\x00')

    def print_barcode(
        self,
        data: str,
        barcode_type: str = 'CODE128',
        height: int = 64,
        width: int = 3,
        text_position: str = 'below',
        align: str = 'center',
        cut: bool = True
    ) -> bool:
        """Print barcode."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            self._print_barcode_internal(data, barcode_type, height, width, text_position, align)
            self.printer.text("\n")

            if cut:
                self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing barcode: {e}")
            self.disconnect()
            return False

    # =========================================================================
    # QR Code Printing
    # =========================================================================

    def _print_qr_internal(
        self,
        data: str,
        size: int,
        error_correction: str,
        align: str
    ):
        """Internal method for printing QR code."""
        if not self.printer:
            return

        self.printer.set(align=align)

        try:
            ec_map = {'L': 1, 'M': 0, 'Q': 3, 'H': 2}
            ec = ec_map.get(error_correction, 0)
            self.printer.qr(data, ec=ec, size=size)
        except Exception:
            # Fallback: manual ESC/POS commands
            data_bytes = data.encode('utf-8')
            data_len = len(data_bytes) + 3

            # QR model
            self.printer._raw(b'\x1d\x28\x6b\x04\x00\x31\x41\x32\x00')

            # Module size
            self.printer._raw(bytes([0x1d, 0x28, 0x6b, 0x03, 0x00, 0x31, 0x43, size]))

            # Error correction level
            ec_byte = {'L': 48, 'M': 49, 'Q': 50, 'H': 51}.get(error_correction, 49)
            self.printer._raw(bytes([0x1d, 0x28, 0x6b, 0x03, 0x00, 0x31, 0x45, ec_byte]))

            # Store data
            pL = data_len % 256
            pH = data_len // 256
            self.printer._raw(bytes([0x1d, 0x28, 0x6b, pL, pH, 0x31, 0x50, 0x30]) + data_bytes)

            # Print
            self.printer._raw(b'\x1d\x28\x6b\x03\x00\x31\x51\x30')

    def print_qr_code(
        self,
        data: str,
        size: int = 6,
        error_correction: str = 'M',
        align: str = 'center',
        cut: bool = True
    ) -> bool:
        """Print QR code."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            self._print_qr_internal(data, size, error_correction, align)
            self.printer.text("\n")

            if cut:
                self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing QR code: {e}")
            self.disconnect()
            return False

    # =========================================================================
    # Image Printing
    # =========================================================================

    def print_image(
        self,
        image_base64: str,
        align: str = 'center',
        high_density: bool = True,
        cut: bool = True
    ) -> bool:
        """Print image from base64."""
        if not PIL_AVAILABLE:
            logger.error("PIL not available. Install with: pip install Pillow")
            return False

        if not self.printer:
            if not self.connect():
                return False

        try:
            image_data = base64.b64decode(image_base64)
            image = Image.open(BytesIO(image_data))

            if image.mode != '1':
                image = image.convert('L')

            if image.width > self.PAPER_WIDTH_PX:
                ratio = self.PAPER_WIDTH_PX / image.width
                new_height = int(image.height * ratio)
                image = image.resize((self.PAPER_WIDTH_PX, new_height), Image.Resampling.LANCZOS)

            image = image.convert('1')

            self.printer.set(align=align)

            impl = 'bitImageColumn' if high_density else 'bitImageRaster'
            self.printer.image(image, impl=impl)

            self.printer.text("\n")

            if cut:
                self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing image: {e}")
            self.disconnect()
            return False

    # =========================================================================
    # Test Page
    # =========================================================================

    def print_test_page(self) -> bool:
        """Print test page with all features."""
        if not self.printer:
            if not self.connect():
                return False

        try:
            # Title
            self._apply_style({'align': 'center', 'bold': True, 'size': 'double'})
            self.printer.text("PAGINA DE PRUEBA\n")
            self._reset_style()

            self.printer.text("=" * 32 + "\n\n")

            # Info
            self.printer.set(align='center')
            self.printer.text("JALTECH POS 58mm\n")
            self.printer.text(f"Vendor: {hex(self.vendor_id)}\n")
            self.printer.text(f"Product: {hex(self.product_id)}\n")
            self.printer.text(datetime.now().strftime("%d/%m/%Y %H:%M:%S\n"))

            self.printer.text("\n" + "-" * 32 + "\n")

            # Alignments
            self.printer.text("TEST DE ALINEACION:\n")
            self.printer.set(align='left')
            self.printer.text("Izquierda\n")
            self.printer.set(align='center')
            self.printer.text("Centro\n")
            self.printer.set(align='right')
            self.printer.text("Derecha\n")

            self.printer.set(align='left')
            self.printer.text("\n" + "-" * 32 + "\n")

            # Styles
            self.printer.text("TEST DE ESTILOS:\n")
            self.printer.set(bold=True)
            self.printer.text("Negrita\n")
            self.printer.set(bold=False)

            self._apply_style({'underline': True})
            self.printer.text("Subrayado\n")
            self._reset_style()

            self._apply_style({'size': 'double_height'})
            self.printer.text("Doble alto\n")
            self._reset_style()

            self._apply_style({'size': 'double_width'})
            self.printer.text("Doble ancho\n")
            self._reset_style()

            self._apply_style({'size': 'double'})
            self.printer.text("Doble\n")
            self._reset_style()

            self._apply_style({'inverted': True})
            self.printer.text("Invertido\n")
            self._reset_style()

            self.printer.text("\n" + "-" * 32 + "\n")

            # Characters
            self.printer.text("TEST CARACTERES:\n")
            self.printer.text("0123456789\n")
            self.printer.text("ABCDEFGHIJ\n")
            self.printer.text("abcdefghij\n")
            self.printer.text("!@#$%^&*()\n")

            self.printer.text("\n" + "-" * 32 + "\n")

            # Barcode
            self.printer.text("TEST CODIGO BARRAS:\n")
            self._print_barcode_internal("123456789012", "EAN13", 50, 2, "below", "center")

            self.printer.text("\n" + "-" * 32 + "\n")

            # QR
            self.printer.text("TEST QR CODE:\n")
            self._print_qr_internal("https://github.com", 6, "M", "center")

            self.printer.text("\n" + "=" * 32 + "\n")
            self.printer.set(align='center')
            self.printer.text("FIN DE PRUEBA\n\n\n")

            self.printer.cut()

            return True
        except Exception as e:
            logger.error(f"Error printing test page: {e}")
            self.disconnect()
            return False


def find_usb_printers() -> list[dict]:
    """
    Find connected USB printers.
    Useful for finding vendor_id and product_id.
    """
    printers = []
    devices = usb.core.find(find_all=True)

    for device in devices:
        try:
            printers.append({
                "vendor_id": hex(device.idVendor),
                "product_id": hex(device.idProduct),
                "manufacturer": usb.util.get_string(device, device.iManufacturer) if device.iManufacturer else "Unknown",
                "product": usb.util.get_string(device, device.iProduct) if device.iProduct else "Unknown"
            })
        except Exception:
            printers.append({
                "vendor_id": hex(device.idVendor),
                "product_id": hex(device.idProduct),
                "manufacturer": "Unknown",
                "product": "Unknown"
            })

    return printers
