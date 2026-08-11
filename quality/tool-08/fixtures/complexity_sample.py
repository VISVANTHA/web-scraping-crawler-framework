def complex_route(page_type, title, links, items):
    warnings = []
    status = 'ok'
    if not title:
        status = 'partial'
        warnings.append('missing_title')
        if not links and not items:
            status = 'empty'
            warnings.append('empty_page')
            return status, warnings
        elif links and not items:
            warnings.append('links_only')
        else:
            warnings.append('items_only')
    else:
        if page_type == 'product':
            if not items:
                status = 'partial'
                warnings.append('product_without_items')
            elif len(items) > 1:
                warnings.append('multiple_product_items')
                if any(i.get('price') for i in items):
                    warnings.append('priced')
                else:
                    warnings.append('unpriced')
        elif page_type == 'index':
            if not links:
                warnings.append('index_without_links')
            if not items:
                warnings.append('index_without_items')
            if links and items and len(links) > 3:
                warnings.append('busy_index')
        else:
            if not links and not items:
                status = 'empty'
                warnings.append('no_extractable_content')
            elif links:
                warnings.append('unknown_with_links')
            else:
                warnings.append('unknown_with_items')
    return status, warnings
