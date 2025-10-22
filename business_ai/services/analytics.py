from __future__ import annotations
from typing import Dict, Any
from datetime import datetime, timedelta
from django.conf import settings
from django.apps import apps as django_apps
from django.db.models import Sum, F, FloatField, Value
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth


class SalesAnalyticsService:
    """
    Aggregates sales data for daily/weekly/monthly periods with flexible field mapping.

    Configuration may be provided via settings.BUSINESS_AI, e.g.:
    BUSINESS_AI = {
        'SALE_MODEL': 'billing.Sale',
        'PRODUCT_MODEL': 'billing.Product',
        'CUSTOMER_MODEL': 'billing.Customer',
        'FIELDS': {
            'date_field': 'created_at',
            'product_fk': 'product',
            'product_name': 'name',
            'quantity': 'quantity',
            'price': 'price',
            'cost': 'cost',
        }
    }
    If not provided, will try to auto-detect a fallback using trip.Booking/Package.
    """

    def __init__(self, sale_model=None, product_model=None, customer_model=None) -> None:
        cfg: Dict[str, Any] = getattr(settings, 'BUSINESS_AI', {}) or {}
        self.fields: Dict[str, Any] = cfg.get('FIELDS', {}) or {}

        # Resolve models in priority order: explicit arg > settings > sane defaults > fallback to trip.Booking
        self.Sale = sale_model or self._get_model_from_cfg(cfg.get('SALE_MODEL')) or self._try_default_sale_models()
        self.Product = product_model or self._get_model_from_cfg(cfg.get('PRODUCT_MODEL'))
        self.Customer = customer_model or self._get_model_from_cfg(cfg.get('CUSTOMER_MODEL'))

        # If no fields provided, pick sensible defaults depending on detected model
        if not self.fields:
            if self.Sale and self.Sale._meta.label_lower == 'trip.booking':
                # Trip fallback mapping
                self.fields = {
                    'date_field': 'booked_on',  # or booking_date
                    'product_fk': 'package',
                    'product_name': 'name',
                    'quantity': None,  # treat as 1 booking
                    'price': 'package__price',
                    'cost': None,
                }
            else:
                # Generic retail defaults
                self.fields = {
                    'date_field': 'created_at',
                    'product_fk': 'product',
                    'product_name': 'name',
                    'quantity': 'quantity',
                    'price': 'price',
                    'cost': 'cost',
                }

    def _get_model_from_cfg(self, dotted_path: str | None):
        if not dotted_path:
            return None
        try:
            app_label, model_name = dotted_path.split('.')
            return django_apps.get_model(app_label, model_name)
        except Exception:
            return None

    def _try_default_sale_models(self):
        # Try billing.Sale
        for candidate in [('billing', 'Sale'), ('trip', 'Booking')]:
            try:
                model = django_apps.get_model(*candidate)
                if model:
                    return model
            except Exception:
                continue
        return None

    def _get_time_ranges(self) -> Dict[str, tuple[datetime, datetime]]:
        now = datetime.now()
        return {
            'daily': (now - timedelta(days=1), now),
            'weekly': (now - timedelta(days=7), now),
            'monthly': (now - timedelta(days=30), now),
        }

    def _base_queryset(self):
        if not self.Sale:
            return None
        product_fk = self.fields.get('product_fk')
        if product_fk:
            return self.Sale.objects.select_related(product_fk)
        return self.Sale.objects.all()

    def _F(self, field: str | None):
        if not field:
            return None
        return F(field)

    def aggregate(self) -> Dict[str, Any]:
        qs = self._base_queryset()
        if qs is None:
            return {
                'error': 'Sale model not found. Configure BUSINESS_AI in settings or pass models to SalesAnalyticsService.'
            }

        date_field: str | None = self.fields.get('date_field')
        quantity_field: str | None = self.fields.get('quantity')
        price_field: str | None = self.fields.get('price')
        cost_field: str | None = self.fields.get('cost')
        product_fk: str | None = self.fields.get('product_fk')
        product_name_field: str | None = self.fields.get('product_name')

        ranges = self._get_time_ranges()
        out: Dict[str, Any] = {
            'timeseries': {},
            'top_products': {},
            'bottom_products': {},
            'totals': {},
        }

        qty_expr = self._F(quantity_field) or Value(1)
        price_expr = self._F(price_field) or Value(0)
        cost_per_unit_expr = self._F(cost_field) if cost_field else None

        revenue_calc = qty_expr * price_expr
        cost_calc = (qty_expr * cost_per_unit_expr) if cost_per_unit_expr is not None else Value(0)

        for label, (start, end) in ranges.items():
            period_qs = qs
            if date_field:
                # between start and end inclusive
                kwargs = {f'{date_field}__gte': start, f'{date_field}__lte': end}
                period_qs = period_qs.filter(**kwargs)

            agg = period_qs.aggregate(
                total_revenue=Sum(revenue_calc, output_field=FloatField()),
                total_cost=Sum(cost_calc, output_field=FloatField()),
            )
            total_revenue = float(agg.get('total_revenue') or 0.0)
            total_cost = float(agg.get('total_cost') or 0.0)
            total_profit = total_revenue - total_cost
            out['totals'][label] = {
                'revenue': total_revenue,
                'cost': total_cost,
                'profit': total_profit,
            }

            # Time series by period
            series = []
            if date_field:
                trunc_fn = {'daily': TruncDay, 'weekly': TruncWeek, 'monthly': TruncMonth}[label]
                grouped = (
                    period_qs
                    .annotate(period=trunc_fn(date_field))
                    .values('period')
                    .annotate(
                        revenue=Sum(revenue_calc, output_field=FloatField()),
                        cost=Sum(cost_calc, output_field=FloatField()),
                    )
                    .order_by('period')
                )
                for row in grouped:
                    period_label = row.get('period')
                    revenue_val = float(row.get('revenue') or 0.0)
                    cost_val = float(row.get('cost') or 0.0)
                    series.append({
                        'period': str(period_label) if period_label is not None else label,
                        'revenue': revenue_val,
                        'cost': cost_val,
                        'profit': revenue_val - cost_val,
                    })
            else:
                # No date field; single bucket
                series.append({
                    'period': label,
                    'revenue': total_revenue,
                    'cost': total_cost,
                    'profit': total_profit,
                })
            out['timeseries'][label] = series

            # Top/bottom products by revenue
            values_fields = []
            if product_fk:
                values_fields.append(f'{product_fk}__id')
                if product_name_field:
                    values_fields.append(f'{product_fk}__{product_name_field}')
            product_group = (
                period_qs
                .values(*values_fields) if values_fields else period_qs
            )
            product_group = (
                product_group
                .annotate(revenue=Sum(revenue_calc, output_field=FloatField()))
                .order_by('-revenue')
            )
            product_rows = list(product_group[:10]) if values_fields else []
            out['top_products'][label] = product_rows[:5]
            out['bottom_products'][label] = list(reversed(product_rows[-5:]))

        return out
