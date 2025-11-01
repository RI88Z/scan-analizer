import unittest
import sys
import os
import tempfile
import shutil
from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/')))

from rag import VectorDBManager
from file_loaders import Document, Page


class TestVectorDBManager(unittest.TestCase):
    def setUp(self):
        self.test_db_path = tempfile.mkdtemp()
        self.db_manager = VectorDBManager(self.test_db_path)
        self.collection_id = "test_collection"
        
        self.test_text_short = "Python is a high-level programming language."
        self.test_text_long = """
        Python is a high-level programming language. It supports multiple programming paradigms.
        Python has dynamic typing and automatic memory management. It is widely used for web development,
        data science, artificial intelligence, and automation. The Python Software Foundation manages
        the development of Python.
        """ * 5
        
        self.dummy_image = Image.new('RGB', (100, 100), color='white')
    
    def tearDown(self):
        if os.path.exists(self.test_db_path):
            shutil.rmtree(self.test_db_path)
    
    def test_initialization(self):
        self.assertIsNotNone(self.db_manager.model)
        self.assertIsNotNone(self.db_manager.client)
    
    def test_add_single_document_single_page(self):
        page = Page(page_idx=0, img=self.dummy_image, text=self.test_text_short)
        document = Document(file_path="test.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], self.collection_id)
        
        collection = self.db_manager.client.get_collection(self.collection_id)
        self.assertIsNotNone(collection)
        
        count = collection.count()
        self.assertGreater(count, 0)
    
    def test_add_single_document_multiple_pages(self):
        document = Document(file_path="test.pdf", page_num=3)
        
        page1 = Page(page_idx=0, img=self.dummy_image, text="First page content about Python.")
        page2 = Page(page_idx=1, img=self.dummy_image, text="Second page content about FastAPI.")
        page3 = Page(page_idx=2, img=self.dummy_image, text="Third page content about databases.")
        
        document.add_page(page1)
        document.add_page(page2)
        document.add_page(page3)
        
        self.db_manager.add_documents([document], self.collection_id)
        
        collection = self.db_manager.client.get_collection(self.collection_id)
        count = collection.count()
        
        self.assertGreaterEqual(count, 3)
    
    def test_add_multiple_documents(self):
        doc1 = Document(file_path="doc1.pdf", page_num=1)
        doc1.add_page(Page(page_idx=0, img=self.dummy_image, text="Content of document one."))
        
        doc2 = Document(file_path="doc2.pdf", page_num=1)
        doc2.add_page(Page(page_idx=0, img=self.dummy_image, text="Content of document two."))
        
        doc3 = Document(file_path="doc3.pdf", page_num=1)
        doc3.add_page(Page(page_idx=0, img=self.dummy_image, text="Content of document three."))
        
        self.db_manager.add_documents([doc1, doc2, doc3], self.collection_id)
        
        collection = self.db_manager.client.get_collection(self.collection_id)
        count = collection.count()
        
        self.assertGreaterEqual(count, 3)
    
    def test_chunking_long_text(self):
        page = Page(page_idx=0, img=self.dummy_image, text=self.test_text_long)
        document = Document(file_path="long.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], self.collection_id, chunk_size=200, overlap=20)
        
        collection = self.db_manager.client.get_collection(self.collection_id)
        count = collection.count()
        
        self.assertGreater(count, 1)
    
    def test_search_exact_match(self):
        page = Page(page_idx=0, img=self.dummy_image, 
                   text="Python is a programming language. FastAPI is a web framework.")
        document = Document(file_path="test.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], self.collection_id)
        
        results = self.db_manager.search("Python programming", self.collection_id, top_k=1)
        
        self.assertTrue(len(results) > 0)
        self.assertIn("Python", results[0])
    
    def test_search_semantic_match(self):
        document = Document(file_path="test.pdf", page_num=3)
        
        document.add_page(Page(page_idx=0, img=self.dummy_image, 
                              text="Python is an interpreted programming language."))
        document.add_page(Page(page_idx=1, img=self.dummy_image, 
                              text="JavaScript is used for web development."))
        document.add_page(Page(page_idx=2, img=self.dummy_image, 
                              text="Databases store structured data."))
        
        self.db_manager.add_documents([document], self.collection_id)
        
        results = self.db_manager.search("coding language", self.collection_id, top_k=2)
        
        self.assertTrue(len(results) > 0)
        self.assertTrue(any("Python" in result or "JavaScript" in result for result in results))
    
    def test_search_top_k(self):
        document = Document(file_path="test.pdf", page_num=10)
        
        for i in range(10):
            document.add_page(Page(page_idx=i, img=self.dummy_image, 
                                  text=f"Document content number {i}."))
        
        self.db_manager.add_documents([document], self.collection_id, chunk_size=50)
        
        results_top_3 = self.db_manager.search("Document content", self.collection_id, top_k=3)
        results_top_5 = self.db_manager.search("Document content", self.collection_id, top_k=5)
        
        self.assertEqual(len(results_top_3), 3)
        self.assertEqual(len(results_top_5), 5)
    
    def test_search_nonexistent_collection(self):
        with self.assertRaises(Exception):
            self.db_manager.search("test query", "nonexistent_collection")
    
    def test_search_no_results(self):
        page = Page(page_idx=0, img=self.dummy_image, text="Python programming language.")
        document = Document(file_path="test.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], self.collection_id)
        
        results = self.db_manager.search("quantum physics relativity theory", 
                                        self.collection_id, top_k=3)
        
        self.assertIsInstance(results, list)
    
    def test_empty_page_handling(self):
        document = Document(file_path="test.pdf", page_num=3)
        
        document.add_page(Page(page_idx=0, img=self.dummy_image, 
                              text="Content on first page."))
        document.add_page(Page(page_idx=1, img=self.dummy_image, text=None))
        document.add_page(Page(page_idx=2, img=self.dummy_image, 
                              text="Content on third page."))
        
        try:
            self.db_manager.add_documents([document], self.collection_id)
            success = True
        except Exception:
            success = False
        
        self.assertTrue(success)
    
    def test_custom_chunk_size(self):
        page = Page(page_idx=0, img=self.dummy_image, text=self.test_text_long)
        document = Document(file_path="long.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], "small_chunks", chunk_size=100, overlap=10)
        self.db_manager.add_documents([document], "large_chunks", chunk_size=1000, overlap=50)
        
        small_collection = self.db_manager.client.get_collection("small_chunks")
        large_collection = self.db_manager.client.get_collection("large_chunks")
        
        self.assertGreater(small_collection.count(), large_collection.count())
    
    def test_metadata_storage(self):
        page = Page(page_idx=0, img=self.dummy_image, text="Test content for metadata.")
        document = Document(id="doc123", file_path="test.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], self.collection_id)
        
        collection = self.db_manager.client.get_collection(self.collection_id)
        results = collection.get()
        
        self.assertTrue(len(results['metadatas']) > 0)
        metadata = results['metadatas'][0]
        
        self.assertIn('doc', metadata)
        self.assertIn('page', metadata)
        self.assertIn('chunk', metadata)
        self.assertIn('chunk_length', metadata)
        
        self.assertEqual(metadata['doc'], "doc123")
    
    def test_multiple_collections(self):
        doc1 = Document(file_path="doc1.pdf", page_num=1)
        doc1.add_page(Page(page_idx=0, img=self.dummy_image, 
                          text="Content for collection one."))
        
        doc2 = Document(file_path="doc2.pdf", page_num=1)
        doc2.add_page(Page(page_idx=0, img=self.dummy_image, 
                          text="Content for collection two."))
        
        self.db_manager.add_documents([doc1], "collection_1")
        self.db_manager.add_documents([doc2], "collection_2")
        
        results_1 = self.db_manager.search("collection one", "collection_1")
        results_2 = self.db_manager.search("collection two", "collection_2")
        
        self.assertIn("one", results_1[0])
        self.assertIn("two", results_2[0])
    
    def test_overlap_parameter(self):
        page = Page(page_idx=0, img=self.dummy_image, text="A" * 1000)
        document = Document(file_path="test.pdf", page_num=1, pages=[page])
        
        self.db_manager.add_documents([document], "no_overlap", chunk_size=200, overlap=0)
        self.db_manager.add_documents([document], "with_overlap", chunk_size=200, overlap=50)
        
        no_overlap_collection = self.db_manager.client.get_collection("no_overlap")
        with_overlap_collection = self.db_manager.client.get_collection("with_overlap")
        
        self.assertGreater(with_overlap_collection.count(), no_overlap_collection.count())
    
    def test_special_characters_handling(self):
        special_text = "Test with special chars: @#$%^&*()[]{}|\\<>?/~`"
        page = Page(page_idx=0, img=self.dummy_image, text=special_text)
        document = Document(file_path="test.pdf", page_num=1, pages=[page])
        
        try:
            self.db_manager.add_documents([document], self.collection_id)
            results = self.db_manager.search("special chars", self.collection_id)
            success = True
        except Exception:
            success = False
        
        self.assertTrue(success)
    
    def test_unicode_handling(self):
        unicode_text = "Test with Unicode: 你好世界 Привет مرحبا 🚀🎉"
        page = Page(page_idx=0, img=self.dummy_image, text=unicode_text)
        document = Document(file_path="test.pdf", page_num=1, pages=[page])
        
        try:
            self.db_manager.add_documents([document], self.collection_id)
            results = self.db_manager.search("Unicode", self.collection_id)
            success = True
        except Exception:
            success = False
        
        self.assertTrue(success)


if __name__ == '__main__':
    unittest.main()