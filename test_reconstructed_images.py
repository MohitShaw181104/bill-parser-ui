#!/usr/bin/env python3
"""
Test script to verify reconstructed image generation functionality
"""

import sys
import os
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.image_processor import ImageProcessor
from PIL import Image
import io


def test_text_image_generation():
    """Test reconstructed text image generation"""
    print("=" * 50)
    print("Testing TEXT_IMAGE Generation")
    print("=" * 50)
    
    processor = ImageProcessor()
    
    # Create sample paragraph data
    sample_text_data = {
        'raw_text': 'This is a sample paragraph extracted from a handwritten document. It contains multiple lines of text that should be properly formatted on a white background with proper margins and line spacing.',
        'source_type': 'handwritten_paragraph',
        'page_size': 'A4'
    }
    
    try:
        # Generate reconstructed text image
        text_image = processor.generate_reconstructed_text_image(sample_text_data)
        
        # Verify image properties
        assert text_image is not None, "Text image generation returned None"
        assert text_image.mode == 'RGB', f"Image mode should be RGB, got {text_image.mode}"
        assert text_image.size[0] == 1200, f"Image width should be 1200, got {text_image.size[0]}"
        assert text_image.size[1] == 1600, f"Image height should be 1600, got {text_image.size[1]}"
        
        # Convert to bytes
        image_bytes = processor.get_image_bytes(text_image, 'PNG')
        assert image_bytes is not None, "Failed to convert image to bytes"
        assert len(image_bytes) > 0, "Image bytes are empty"
        
        # Verify it's a valid PNG
        test_image = Image.open(io.BytesIO(image_bytes))
        assert test_image.format == 'PNG', f"Image format should be PNG, got {test_image.format}"
        
        print("✅ TEXT_IMAGE Generation: PASSED")
        print(f"   - Image size: {text_image.size}")
        print(f"   - Image bytes: {len(image_bytes)} bytes")
        return True
        
    except Exception as e:
        print(f"❌ TEXT_IMAGE Generation: FAILED")
        print(f"   Error: {str(e)}")
        return False


def test_table_image_generation():
    """Test reconstructed table image generation"""
    print("=" * 50)
    print("Testing TABLE_IMAGE Generation")
    print("=" * 50)
    
    processor = ImageProcessor()
    
    # Create sample table data
    sample_table_data = {
        'headers': ['Product', 'Quantity', 'Price', 'Total'],
        'rows': [
            ['Apple', '5', '$2.50', '$12.50'],
            ['Banana', '3', '$1.50', '$4.50'],
            ['Orange', '4', '$3.00', '$12.00'],
            ['Mango', '2', '$4.50', '$9.00']
        ],
        'source_type': 'handwritten_table',
        'table_analysis': {
            'detected_column_count': 4,
            'detected_row_count': 4
        }
    }
    
    try:
        # Generate reconstructed table image
        table_image = processor.generate_reconstructed_table_image(sample_table_data)
        
        # Verify image properties
        assert table_image is not None, "Table image generation returned None"
        assert table_image.mode == 'RGB', f"Image mode should be RGB, got {table_image.mode}"
        assert table_image.size[0] == 1200, f"Image width should be 1200, got {table_image.size[0]}"
        assert table_image.size[1] == 1600, f"Image height should be 1600, got {table_image.size[1]}"
        
        # Convert to bytes
        image_bytes = processor.get_image_bytes(table_image, 'PNG')
        assert image_bytes is not None, "Failed to convert image to bytes"
        assert len(image_bytes) > 0, "Image bytes are empty"
        
        # Verify it's a valid PNG
        test_image = Image.open(io.BytesIO(image_bytes))
        assert test_image.format == 'PNG', f"Image format should be PNG, got {test_image.format}"
        
        print("✅ TABLE_IMAGE Generation: PASSED")
        print(f"   - Image size: {table_image.size}")
        print(f"   - Image bytes: {len(image_bytes)} bytes")
        print(f"   - Table rows: {len(sample_table_data['rows'])}")
        print(f"   - Table columns: {len(sample_table_data['headers'])}")
        return True
        
    except Exception as e:
        print(f"❌ TABLE_IMAGE Generation: FAILED")
        print(f"   Error: {str(e)}")
        return False


def test_supported_formats():
    """Test supported formats retrieval"""
    print("=" * 50)
    print("Testing Supported Formats")
    print("=" * 50)
    
    processor = ImageProcessor()
    
    try:
        # Test formats for each document type
        doc_types = [
            'handwritten_table',
            'handwritten_paragraph',
            'handwritten_notes',
            'bill_invoice',
            'old_document'
        ]
        
        all_passed = True
        for doc_type in doc_types:
            formats = processor.get_supported_formats(doc_type)
            print(f"   {doc_type}: {formats}")
            
            # Verify formats are lists of strings
            assert isinstance(formats, list), f"Formats should be list, got {type(formats)}"
            assert all(isinstance(f, str) for f in formats), "All formats should be strings"
            
            # Verify document type specific formats
            if doc_type == 'handwritten_table':
                assert 'CSV' in formats, "Table should support CSV"
                assert 'XLSX' in formats, "Table should support XLSX"
                assert 'TABLE_IMAGE' in formats, "Table should support TABLE_IMAGE"
                assert 'PNG' not in formats, "Table should NOT support PNG"
            elif doc_type == 'handwritten_paragraph':
                assert 'TEXT_IMAGE' in formats, "Paragraph should support TEXT_IMAGE"
                assert 'TXT' in formats, "Paragraph should support TXT"
                assert 'XLSX' not in formats, "Paragraph should NOT support XLSX"
            elif doc_type == 'handwritten_notes':
                assert 'TXT' in formats, "Notes should support TXT"
                assert 'XLSX' not in formats, "Notes should NOT support XLSX"
        
        print("✅ Supported Formats: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Supported Formats: FAILED")
        print(f"   Error: {str(e)}")
        return False


def test_image_format_conversion():
    """Test image format conversion (PNG, JPG, BMP, GIF)"""
    print("=" * 50)
    print("Testing Image Format Conversion")
    print("=" * 50)
    
    processor = ImageProcessor()
    
    # Create a simple test image
    test_image = Image.new('RGB', (100, 100), color='white')
    
    try:
        formats_to_test = ['PNG', 'JPG', 'BMP']
        
        all_passed = True
        for fmt in formats_to_test:
            try:
                image_bytes = processor.get_image_bytes(test_image, fmt)
                assert image_bytes is not None, f"Failed to convert to {fmt}"
                assert len(image_bytes) > 0, f"Bytes for {fmt} are empty"
                
                # Verify format
                verify_img = Image.open(io.BytesIO(image_bytes))
                print(f"   ✓ {fmt}: {len(image_bytes)} bytes")
            except Exception as e:
                print(f"   ✗ {fmt}: {str(e)}")
                all_passed = False
        
        if all_passed:
            print("✅ Image Format Conversion: PASSED")
        else:
            print("⚠️  Image Format Conversion: PARTIAL")
        
        return all_passed
        
    except Exception as e:
        print(f"❌ Image Format Conversion: FAILED")
        print(f"   Error: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("\n")
    print("█" * 50)
    print("RECONSTRUCTED IMAGE GENERATION TEST SUITE")
    print("█" * 50)
    print("\n")
    
    results = []
    
    # Run all tests
    results.append(("Text Image Generation", test_text_image_generation()))
    results.append(("Table Image Generation", test_table_image_generation()))
    results.append(("Supported Formats", test_supported_formats()))
    results.append(("Image Format Conversion", test_image_format_conversion()))
    
    # Summary
    print("\n")
    print("=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Reconstructed image functionality is working correctly.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
