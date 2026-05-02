import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from tkinter.scrolledtext import ScrolledText

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


@dataclass
class PaymentDetail:
    period: int
    payment: Decimal
    principal: Decimal
    interest: Decimal
    remaining: Decimal
    commercial_principal: Optional[Decimal] = None
    commercial_interest: Optional[Decimal] = None
    fund_principal: Optional[Decimal] = None
    fund_interest: Optional[Decimal] = None
    c_remaining: Optional[Decimal] = None
    f_remaining: Optional[Decimal] = None


@dataclass
class LoanResult:
    monthly_payment: Decimal
    first_month_payment: Decimal
    last_month_payment: Decimal
    total_payment: Decimal
    total_interest: Decimal
    total_principal: Decimal
    monthly_decrease: Decimal
    details: List[PaymentDetail]


def format_currency(value: Decimal) -> str:
    return f"{value.quantize(Decimal('0.00'), rounding=ROUND_HALF_UP):,.2f}"


def calculate_equal_principal_interest(
    principal: Decimal, 
    annual_rate: Decimal, 
    years: int
) -> Tuple[Decimal, Decimal, Decimal, List[PaymentDetail]]:
    monthly_rate = annual_rate / Decimal('12') / Decimal('100')
    months = years * 12
    
    if monthly_rate == 0:
        monthly_payment = principal / months
        total_payment = principal
        total_interest = Decimal(0)
        details = []
        remaining = principal
        for i in range(1, months + 1):
            principal_payment = monthly_payment
            interest_payment = Decimal(0)
            remaining -= principal_payment
            details.append(PaymentDetail(
                period=i,
                payment=monthly_payment,
                principal=principal_payment,
                interest=interest_payment,
                remaining=max(remaining, Decimal(0))
            ))
        return monthly_payment, total_payment, total_interest, details
    
    monthly_payment = principal * monthly_rate * (1 + monthly_rate) ** months / ((1 + monthly_rate) ** months - 1)
    total_payment = monthly_payment * months
    total_interest = total_payment - principal
    
    details = []
    remaining = principal
    
    for i in range(1, months + 1):
        interest_payment = remaining * monthly_rate
        principal_payment = monthly_payment - interest_payment
        remaining -= principal_payment
        
        details.append(PaymentDetail(
            period=i,
            payment=monthly_payment,
            principal=principal_payment,
            interest=interest_payment,
            remaining=max(remaining, Decimal(0))
        ))
    
    return monthly_payment, total_payment, total_interest, details


def calculate_equal_principal(
    principal: Decimal, 
    annual_rate: Decimal, 
    years: int
) -> Tuple[Decimal, Decimal, Decimal, Decimal, List[PaymentDetail]]:
    monthly_rate = annual_rate / Decimal('12') / Decimal('100')
    months = years * 12
    
    if monthly_rate == 0:
        monthly_principal = principal / months
        total_payment = principal
        total_interest = Decimal(0)
        first_month_payment = monthly_principal
        details = []
        remaining = principal
        for i in range(1, months + 1):
            principal_payment = monthly_principal
            interest_payment = Decimal(0)
            payment = principal_payment + interest_payment
            remaining -= principal_payment
            details.append(PaymentDetail(
                period=i,
                payment=payment,
                principal=principal_payment,
                interest=interest_payment,
                remaining=max(remaining, Decimal(0))
            ))
        return first_month_payment, monthly_principal, total_payment, total_interest, details
    
    monthly_principal = principal / months
    total_interest = Decimal(0)
    details = []
    remaining = principal
    first_month_payment = None
    
    for i in range(1, months + 1):
        interest_payment = remaining * monthly_rate
        principal_payment = monthly_principal
        payment = principal_payment + interest_payment
        
        if i == 1:
            first_month_payment = payment
        
        total_interest += interest_payment
        remaining -= principal_payment
        
        details.append(PaymentDetail(
            period=i,
            payment=payment,
            principal=principal_payment,
            interest=interest_payment,
            remaining=max(remaining, Decimal(0))
        ))
    
    total_payment = principal + total_interest
    
    return first_month_payment, monthly_principal, total_payment, total_interest, details


def calculate_combination_equal_principal(
    commercial_principal: Decimal, 
    commercial_rate: Decimal, 
    fund_principal: Decimal, 
    fund_rate: Decimal, 
    years: int
) -> Tuple[Decimal, Decimal, Decimal, Decimal, List[PaymentDetail]]:
    c_monthly_rate = commercial_rate / Decimal('12') / Decimal('100')
    f_monthly_rate = fund_rate / Decimal('12') / Decimal('100')
    months = years * 12
    
    c_monthly_principal = commercial_principal / months
    f_monthly_principal = fund_principal / months
    
    total_interest = Decimal(0)
    details = []
    c_remaining = commercial_principal
    f_remaining = fund_principal
    first_month_payment = None
    
    for i in range(1, months + 1):
        c_interest = c_remaining * c_monthly_rate
        f_interest = f_remaining * f_monthly_rate
        
        total_interest_payment = c_interest + f_interest
        total_principal_payment = c_monthly_principal + f_monthly_principal
        total_payment = total_principal_payment + total_interest_payment
        
        if i == 1:
            first_month_payment = total_payment
        
        total_interest += total_interest_payment
        c_remaining -= c_monthly_principal
        f_remaining -= f_monthly_principal
        
        details.append(PaymentDetail(
            period=i,
            payment=total_payment,
            principal=total_principal_payment,
            interest=total_interest_payment,
            remaining=max(c_remaining, Decimal(0)) + max(f_remaining, Decimal(0)),
            commercial_principal=c_monthly_principal,
            commercial_interest=c_interest,
            fund_principal=f_monthly_principal,
            fund_interest=f_interest,
            c_remaining=max(c_remaining, Decimal(0)),
            f_remaining=max(f_remaining, Decimal(0))
        ))
    
    total_principal = commercial_principal + fund_principal
    total_payment = total_principal + total_interest
    
    return first_month_payment, total_principal, total_payment, total_interest, details


def calculate_combination_equal_principal_interest(
    commercial_principal: Decimal, 
    commercial_rate: Decimal, 
    fund_principal: Decimal, 
    fund_rate: Decimal, 
    years: int
) -> Tuple[Decimal, Decimal, Decimal, Decimal, List[PaymentDetail]]:
    c_monthly_rate = commercial_rate / Decimal('12') / Decimal('100')
    f_monthly_rate = fund_rate / Decimal('12') / Decimal('100')
    months = years * 12
    total_principal = commercial_principal + fund_principal
    
    if c_monthly_rate > 0:
        c_monthly_payment = commercial_principal * c_monthly_rate * (1 + c_monthly_rate) ** months / ((1 + c_monthly_rate) ** months - 1)
    else:
        c_monthly_payment = commercial_principal / months
    
    if f_monthly_rate > 0:
        f_monthly_payment = fund_principal * f_monthly_rate * (1 + f_monthly_rate) ** months / ((1 + f_monthly_rate) ** months - 1)
    else:
        f_monthly_payment = fund_principal / months
    
    epi_monthly_payment = c_monthly_payment + f_monthly_payment
    epi_total = epi_monthly_payment * months
    epi_total_interest = epi_total - total_principal
    
    c_remaining = commercial_principal
    f_remaining = fund_principal
    details = []
    
    for i in range(1, months + 1):
        c_interest = c_remaining * c_monthly_rate
        f_interest = f_remaining * f_monthly_rate
        
        c_principal = c_monthly_payment - c_interest
        f_principal = f_monthly_payment - f_interest
        
        total_principal_payment = c_principal + f_principal
        total_interest_payment = c_interest + f_interest
        total_payment = epi_monthly_payment
        
        c_remaining -= c_principal
        f_remaining -= f_principal
        
        details.append(PaymentDetail(
            period=i,
            payment=total_payment,
            principal=total_principal_payment,
            interest=total_interest_payment,
            remaining=max(c_remaining, Decimal(0)) + max(f_remaining, Decimal(0)),
            commercial_principal=c_principal,
            commercial_interest=c_interest,
            fund_principal=f_principal,
            fund_interest=f_interest,
            c_remaining=max(c_remaining, Decimal(0)),
            f_remaining=max(f_remaining, Decimal(0))
        ))
    
    return epi_monthly_payment, total_principal, epi_total, epi_total_interest, details


def generate_details_text(details: List[PaymentDetail], is_combination: bool = False) -> str:
    lines = []
    header = "期数\t\t月供(元)\t\t本金(元)\t\t利息(元)\t\t剩余本金(元)\n"
    header += "-" * 100 + "\n"
    lines.append(header)
    
    for d in details:
        line = (f"{d.period:3d}\t"
               f"{format_currency(d.payment):>12}\t"
               f"{format_currency(d.principal):>12}\t"
               f"{format_currency(d.interest):>12}\t"
               f"{format_currency(d.remaining):>16}\n")
        lines.append(line)
    
    return ''.join(lines)


@dataclass
class CalculationInput:
    loan_type: str
    principal: Optional[Decimal] = None
    rate: Optional[Decimal] = None
    years: Optional[int] = None
    commercial_principal: Optional[Decimal] = None
    commercial_rate: Optional[Decimal] = None
    fund_principal: Optional[Decimal] = None
    fund_rate: Optional[Decimal] = None
    combo_years: Optional[int] = None


@dataclass
class CalculationOutput:
    total_principal: Decimal
    epi_monthly: Decimal
    epi_total: Decimal
    epi_interest: Decimal
    epi_details: List[PaymentDetail]
    ep_first_month: Decimal
    ep_total: Decimal
    ep_interest: Decimal
    ep_details: List[PaymentDetail]
    years: int


def validate_and_calculate(input_data: CalculationInput) -> CalculationOutput:
    loan_type = input_data.loan_type
    
    if loan_type == "组合贷款":
        commercial_principal = input_data.commercial_principal
        commercial_rate = input_data.commercial_rate
        fund_principal = input_data.fund_principal
        fund_rate = input_data.fund_rate
        years = input_data.combo_years
        
        if commercial_principal <= 0 or fund_principal <= 0:
            raise ValueError("贷款本金必须大于0")
        if commercial_rate < 0 or fund_rate < 0:
            raise ValueError("利率不能为负数")
        if years <= 0 or years > 50:
            raise ValueError("贷款年限应在1-50年之间")
        
        total_principal = commercial_principal + fund_principal
        
        ep_first_month, ep_total_principal, ep_total, ep_total_interest, ep_details = \
            calculate_combination_equal_principal(
                commercial_principal, commercial_rate, fund_principal, fund_rate, years
            )
        
        epi_monthly, epi_total_principal, epi_total, epi_total_interest, epi_details = \
            calculate_combination_equal_principal_interest(
                commercial_principal, commercial_rate, fund_principal, fund_rate, years
            )
        
    else:
        principal = input_data.principal
        rate = input_data.rate
        years = input_data.years
        total_principal = principal
        
        if principal <= 0:
            raise ValueError("贷款本金必须大于0")
        if rate < 0:
            raise ValueError("利率不能为负数")
        if years <= 0 or years > 50:
            raise ValueError("贷款年限应在1-50年之间")
        
        epi_monthly, epi_total, epi_total_interest, epi_details = \
            calculate_equal_principal_interest(principal, rate, years)
        
        ep_first_month, ep_monthly_principal, ep_total, ep_total_interest, ep_details = \
            calculate_equal_principal(principal, rate, years)
    
    return CalculationOutput(
        total_principal=total_principal,
        epi_monthly=epi_monthly,
        epi_total=epi_total,
        epi_interest=epi_total_interest,
        epi_details=epi_details,
        ep_first_month=ep_first_month,
        ep_total=ep_total,
        ep_interest=ep_total_interest,
        ep_details=ep_details,
        years=years
    )


class LoanCalculatorUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("房贷计算器")
        self.root.geometry("1000x800")
        self.root.resizable(True, True)
        
        self.loan_type = tk.StringVar(value="商业贷款")
        self.repayment_type = tk.StringVar(value="等额本息")
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        input_frame = ttk.LabelFrame(main_frame, text="贷款信息", padding="10")
        input_frame.pack(fill=tk.X, pady=5)
        
        loan_type_frame = ttk.Frame(input_frame)
        loan_type_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(loan_type_frame, text="贷款类型:").pack(side=tk.LEFT, padx=5)
        loan_types = ["商业贷款", "公积金贷款", "组合贷款"]
        for loan in loan_types:
            ttk.Radiobutton(loan_type_frame, text=loan, value=loan, 
                           variable=self.loan_type, command=self.on_loan_type_change).pack(side=tk.LEFT, padx=10)
        
        self.commercial_frame = ttk.Frame(input_frame)
        self.commercial_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.commercial_frame, text="贷款本金(万元):").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.principal_entry = ttk.Entry(self.commercial_frame, width=15)
        self.principal_entry.grid(row=0, column=1, padx=5, pady=5)
        self.principal_entry.insert(0, "100")
        
        ttk.Label(self.commercial_frame, text="年利率(%):").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.rate_entry = ttk.Entry(self.commercial_frame, width=15)
        self.rate_entry.grid(row=0, column=3, padx=5, pady=5)
        self.rate_entry.insert(0, "3.25")
        
        ttk.Label(self.commercial_frame, text="贷款年限(年):").grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.years_entry = ttk.Entry(self.commercial_frame, width=15)
        self.years_entry.grid(row=0, column=5, padx=5, pady=5)
        self.years_entry.insert(0, "30")
        
        self.combo_frame = ttk.Frame(input_frame)
        
        ttk.Label(self.combo_frame, text="商业贷款(万元):").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.commercial_principal_entry = ttk.Entry(self.combo_frame, width=12)
        self.commercial_principal_entry.grid(row=0, column=1, padx=5, pady=5)
        self.commercial_principal_entry.insert(0, "50")
        
        ttk.Label(self.combo_frame, text="商业利率(%):").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.commercial_rate_entry = ttk.Entry(self.combo_frame, width=12)
        self.commercial_rate_entry.grid(row=0, column=3, padx=5, pady=5)
        self.commercial_rate_entry.insert(0, "3.25")
        
        ttk.Label(self.combo_frame, text="公积金贷款(万元):").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.fund_principal_entry = ttk.Entry(self.combo_frame, width=12)
        self.fund_principal_entry.grid(row=1, column=1, padx=5, pady=5)
        self.fund_principal_entry.insert(0, "50")
        
        ttk.Label(self.combo_frame, text="公积金利率(%):").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.fund_rate_entry = ttk.Entry(self.combo_frame, width=12)
        self.fund_rate_entry.grid(row=1, column=3, padx=5, pady=5)
        self.fund_rate_entry.insert(0, "2.75")
        
        ttk.Label(self.combo_frame, text="贷款年限(年):").grid(row=1, column=4, padx=5, pady=5, sticky=tk.W)
        self.combo_years_entry = ttk.Entry(self.combo_frame, width=12)
        self.combo_years_entry.grid(row=1, column=5, padx=5, pady=5)
        self.combo_years_entry.insert(0, "30")
        
        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="计算对比", command=self.calculate_compare).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="清空", command=self.clear_all).pack(side=tk.LEFT, padx=10)
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.result_frame = ttk.Frame(notebook, padding="5")
        notebook.add(self.result_frame, text="计算结果")
        
        self.summary_frame = ttk.LabelFrame(self.result_frame, text="汇总信息", padding="10")
        self.summary_frame.pack(fill=tk.X, pady=5)
        
        self.equal_principal_interest_label = ttk.Label(self.summary_frame, text="等额本息: ", font=('Arial', 10, 'bold'))
        self.equal_principal_interest_label.pack(anchor=tk.W)
        
        self.equal_principal_label = ttk.Label(self.summary_frame, text="等额本金: ", font=('Arial', 10, 'bold'))
        self.equal_principal_label.pack(anchor=tk.W)
        
        self.compare_label = ttk.Label(self.summary_frame, text="对比: ", font=('Arial', 10, 'bold'))
        self.compare_label.pack(anchor=tk.W)
        
        detail_notebook = ttk.Notebook(self.result_frame)
        detail_notebook.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.epi_detail_frame = ttk.Frame(detail_notebook)
        detail_notebook.add(self.epi_detail_frame, text="等额本息明细")
        
        self.epi_text = ScrolledText(self.epi_detail_frame, width=100, height=20, font=('Consolas', 9))
        self.epi_text.pack(fill=tk.BOTH, expand=True)
        
        self.ep_detail_frame = ttk.Frame(detail_notebook)
        detail_notebook.add(self.ep_detail_frame, text="等额本金明细")
        
        self.ep_text = ScrolledText(self.ep_detail_frame, width=100, height=20, font=('Consolas', 9))
        self.ep_text.pack(fill=tk.BOTH, expand=True)
        
        self.chart_frame = ttk.Frame(notebook, padding="5")
        notebook.add(self.chart_frame, text="图表对比")
        
        self.fig = Figure(figsize=(12, 8), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def on_loan_type_change(self):
        loan_type = self.loan_type.get()
        if loan_type == "组合贷款":
            self.commercial_frame.pack_forget()
            self.combo_frame.pack(fill=tk.X, pady=5)
        else:
            self.combo_frame.pack_forget()
            self.commercial_frame.pack(fill=tk.X, pady=5)
            
            if loan_type == "商业贷款":
                self.rate_entry.delete(0, tk.END)
                self.rate_entry.insert(0, "3.25")
            elif loan_type == "公积金贷款":
                self.rate_entry.delete(0, tk.END)
                self.rate_entry.insert(0, "2.75")
    
    def get_input_data(self) -> CalculationInput:
        loan_type = self.loan_type.get()
        
        if loan_type == "组合贷款":
            return CalculationInput(
                loan_type=loan_type,
                commercial_principal=Decimal(self.commercial_principal_entry.get()) * Decimal('10000'),
                commercial_rate=Decimal(self.commercial_rate_entry.get()),
                fund_principal=Decimal(self.fund_principal_entry.get()) * Decimal('10000'),
                fund_rate=Decimal(self.fund_rate_entry.get()),
                combo_years=int(self.combo_years_entry.get())
            )
        else:
            return CalculationInput(
                loan_type=loan_type,
                principal=Decimal(self.principal_entry.get()) * Decimal('10000'),
                rate=Decimal(self.rate_entry.get()),
                years=int(self.years_entry.get())
            )
    
    def calculate_compare(self):
        try:
            input_data = self.get_input_data()
            output = validate_and_calculate(input_data)
            
            self.display_results(
                self.loan_type.get(),
                output.total_principal,
                output.epi_monthly,
                output.epi_total,
                output.epi_interest,
                output.epi_details,
                output.ep_first_month,
                output.ep_total,
                output.ep_interest,
                output.ep_details,
                output.years
            )
            
            self.create_charts(
                output.total_principal, 
                output.epi_interest, 
                output.ep_interest, 
                output.epi_details, 
                output.ep_details
            )
            
        except ValueError as e:
            messagebox.showerror("输入错误", str(e))
        except Exception as e:
            messagebox.showerror("计算错误", f"计算过程中发生错误: {str(e)}")
    
    def display_results(self, loan_type, principal, 
                        epi_monthly, epi_total, epi_interest, epi_details,
                        ep_first_month, ep_total, ep_interest, ep_details,
                        years):
        months = years * 12
        
        epi_info = (f"等额本息 - 月供: {format_currency(epi_monthly)}元 | "
                   f"还款总额: {format_currency(epi_total)}元 | "
                   f"总利息: {format_currency(epi_interest)}元")
        self.equal_principal_interest_label.config(text=epi_info)
        
        ep_monthly_decrease = (ep_first_month - ep_details[-1].payment) / (months - 1) if months > 1 else Decimal(0)
        ep_info = (f"等额本金 - 首月: {format_currency(ep_first_month)}元 | "
                  f"末月: {format_currency(ep_details[-1].payment)}元 | "
                  f"每月递减: {format_currency(ep_monthly_decrease)}元 | "
                  f"还款总额: {format_currency(ep_total)}元 | "
                  f"总利息: {format_currency(ep_interest)}元")
        self.equal_principal_label.config(text=ep_info)
        
        interest_diff = epi_interest - ep_interest
        monthly_avg_saving = interest_diff / months
        compare_info = (f"等额本金比等额本息少付利息: {format_currency(interest_diff)}元 | "
                       f"平均每月少付: {format_currency(monthly_avg_saving)}元")
        self.compare_label.config(text=compare_info)
        
        is_combination = loan_type == "组合贷款"
        
        self.epi_text.delete(1.0, tk.END)
        epi_text_content = generate_details_text(epi_details, is_combination)
        self.epi_text.insert(tk.END, epi_text_content)
        
        self.ep_text.delete(1.0, tk.END)
        ep_text_content = generate_details_text(ep_details, is_combination)
        self.ep_text.insert(tk.END, ep_text_content)
    
    def create_charts(self, principal, epi_interest, ep_interest, epi_details, ep_details):
        self.fig.clear()
        
        ax1 = self.fig.add_subplot(221)
        labels = ['贷款本金', '利息']
        sizes_epi = [float(principal), float(epi_interest)]
        colors = ['#66b3ff', '#ff9999']
        ax1.pie(sizes_epi, labels=labels, colors=colors, autopct='%1.1f%%',
                startangle=90, textprops={'fontsize': 10})
        ax1.set_title('等额本息 - 本金利息占比', fontsize=12, fontweight='bold')
        ax1.axis('equal')
        
        ax2 = self.fig.add_subplot(222)
        sizes_ep = [float(principal), float(ep_interest)]
        ax2.pie(sizes_ep, labels=labels, colors=colors, autopct='%1.1f%%',
                startangle=90, textprops={'fontsize': 10})
        ax2.set_title('等额本金 - 本金利息占比', fontsize=12, fontweight='bold')
        ax2.axis('equal')
        
        ax3 = self.fig.add_subplot(223)
        periods = min(len(ep_details), 360)
        sample_rate = max(1, periods // 24)
        
        epi_payments = [float(d.payment) for d in epi_details[::sample_rate]]
        ep_payments = [float(d.payment) for d in ep_details[::sample_rate]]
        x_values = list(range(1, len(epi_payments) + 1))
        
        ax3.plot(x_values, epi_payments, label='等额本息', color='#ff6b6b', linewidth=2, marker='o', markersize=3)
        ax3.plot(x_values, ep_payments, label='等额本金', color='#4ecdc4', linewidth=2, marker='s', markersize=3)
        ax3.set_xlabel('还款期数(抽样)', fontsize=10)
        ax3.set_ylabel('月供金额(元)', fontsize=10)
        ax3.set_title('月供金额变化对比', fontsize=12, fontweight='bold')
        ax3.legend(fontsize=9)
        ax3.grid(True, alpha=0.3)
        
        ax4 = self.fig.add_subplot(224)
        methods = ['等额本息', '等额本金']
        interests = [float(epi_interest), float(ep_interest)]
        colors_bar = ['#ff6b6b', '#4ecdc4']
        
        bars = ax4.bar(methods, interests, color=colors_bar, width=0.5)
        ax4.set_ylabel('总利息(万元)', fontsize=10)
        ax4.set_title('两种方式总利息对比', fontsize=12, fontweight='bold')
        
        for bar in bars:
            height = bar.get_height()
            ax4.annotate(f'{height/10000:.2f}万',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=9)
        
        self.fig.tight_layout(pad=3.0)
        self.canvas.draw()
    
    def clear_all(self):
        self.principal_entry.delete(0, tk.END)
        self.principal_entry.insert(0, "100")
        self.rate_entry.delete(0, tk.END)
        self.rate_entry.insert(0, "3.25")
        self.years_entry.delete(0, tk.END)
        self.years_entry.insert(0, "30")
        
        self.commercial_principal_entry.delete(0, tk.END)
        self.commercial_principal_entry.insert(0, "50")
        self.commercial_rate_entry.delete(0, tk.END)
        self.commercial_rate_entry.insert(0, "3.25")
        self.fund_principal_entry.delete(0, tk.END)
        self.fund_principal_entry.insert(0, "50")
        self.fund_rate_entry.delete(0, tk.END)
        self.fund_rate_entry.insert(0, "2.75")
        self.combo_years_entry.delete(0, tk.END)
        self.combo_years_entry.insert(0, "30")
        
        self.equal_principal_interest_label.config(text="等额本息: ")
        self.equal_principal_label.config(text="等额本金: ")
        self.compare_label.config(text="对比: ")
        
        self.epi_text.delete(1.0, tk.END)
        self.ep_text.delete(1.0, tk.END)
        
        self.fig.clear()
        self.canvas.draw()
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = LoanCalculatorUI()
    app.run()
