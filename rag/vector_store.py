import os.path

from langchain_core.documents import Document

from utils.logger_handler import logger
from langchain_chroma import Chroma
from utils.config_handler import chroma_conf
from model.factory import embed_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.path_tool import get_abs_path
from utils.file_handler import pdf_loader, txt_loader, listdir_with_allowed_type, get_file_md5_hex


class VectorStoreService:
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_conf['collection_name'],
            embedding_function=embed_model,
            persist_directory=get_abs_path(chroma_conf['persist_directory']),
        )
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf['chunk_size'],
            chunk_overlap=chroma_conf['chunk_overlap'],
            separators=chroma_conf['separators'],
            length_function=len
        )
    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={'k': chroma_conf['k']})

    def load_document(self):
        """
        从数据文件夹内读取数据文件，转为向量存入向量库
        要计算文件的MD5做去重
        :return:
        """
        def check_md5_hex(md5_for_check):
            if not os.path.exists(get_abs_path(chroma_conf['md5_hex_store'])):
                open(get_abs_path(chroma_conf['md5_hex_store']), 'w', encoding='utf-8').close()
                return False
            with open(get_abs_path(chroma_conf['md5_hex_store']), 'r', encoding='utf-8') as f:
                for line in f.readlines():
                    line = line.strip()
                    if line == md5_for_check:
                        return True
                return False
        def save_md5_hex(md5_for_save):
            with open(get_abs_path(chroma_conf['md5_hex_store']), 'a', encoding='utf-8') as f:
                f.write(md5_for_save + '\n')

        def get_file_documents(read_path):
            if read_path.endswith('.txt'):
                return txt_loader(read_path)
            if read_path.endswith('.pdf'):
                return pdf_loader(read_path)
            return []

        allowed_files_path = listdir_with_allowed_type(
            get_abs_path(chroma_conf['data_path']),
            tuple(chroma_conf['allow_knowledge_file_type']),
        )
        # logger.info(f'{allowed_files_path}')
        for path in allowed_files_path:
            md5_hex = get_file_md5_hex(path)
            if check_md5_hex(md5_hex):
                logger.info(f'[load_document]{path}已经存在知识库，跳过')
                continue
            try:
                documents: list[Document] = get_file_documents(path)
                # logger.info(f'----{documents}')
                if not documents:
                    logger.warning(f'[load_document]{path}内没有数据，跳过')
                    continue

                split_document: list[Document] = self.spliter.split_documents(documents)
                if not split_document:
                    logger.warning(f'[load_document]{path}分片后没有数据，跳过')
                    continue
                # 存入向量库中
                self.vector_store.add_documents(split_document)
                # 记录当前md5，避免重复
                save_md5_hex(md5_hex)

                logger.info(f'[load_document]{path}加载成功')
            except Exception as e:
                # exc_info为True会记录详细错误堆栈
                logger.error(f'[load_document]{path}加载失败：{str(e)}', exc_info=True)


if __name__ == '__main__':
    vs = VectorStoreService()
    vs.load_document()

    retriever = vs.get_retriever()
    res = retriever.invoke("扫地")
    for r in res:
        print(r.page_content)
        print("-"*20)