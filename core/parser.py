import asyncio

from loguru import logger

from constants import QUICKVIEW_URL
from core.models import ResponseData, StartLinkData
from utils.extract_data_from_page import extract_data
from utils.extract_pid import extract_pid_from_url


class ProductParser:
    def __init__(
        self,
        urls,
        client,
        *,
        delay: int = 60,
    ):
        self.client = client
        self.delay = delay
        self.urls = urls
        self.results = []


    @staticmethod
    def extract_data(urls_data: list[ResponseData]):
        return [extract_data(url=data.url, html=data.html) for data in urls_data]

    async def parse(self):
        logger.info(f"{len(self.urls)} urls in start list")

        tasks = []

        for url in self.urls:
            pid = extract_pid_from_url(url=url)

            if not pid:
                raise ValueError("Can't find <pid> (product_id) in url")

            tasks.append(
                self.client.get(
                    url=QUICKVIEW_URL.format(pid=pid),
                )
            )

        results = await asyncio.gather(*tasks)

        validate_results = self.extract_data(results)


        # -------- styles --------
        tasks_for_style = self.create_task_for_parse_styles(validate_results)
        results_with_style = await asyncio.gather(*tasks_for_style)

        validate_results_with_style = self.extract_data(results_with_style)
        self.results.extend(validate_results_with_style)

        for res in validate_results_with_style:
            logger.info(res)

        # -------- wides --------
        tasks_for_wides = self.create_task_for_parse_wides(validate_results_with_style)
        results_with_wides = await asyncio.gather(*tasks_for_wides)

        validate_results_with_wides = self.extract_data(results_with_wides)
        self.results.extend(validate_results_with_wides)

        for res in validate_results_with_wides:
            logger.info(res)

        return self.results

    def create_task_for_parse_styles(self, link_data: list[StartLinkData]) -> list:
        tasks = []

        for result in link_data:
            for style in result.styles:
                tasks.append(
                    self.client.get(
                        url=QUICKVIEW_URL.format(pid=result.pid),
                        params={
                            f"dwvar_{result.pid}_style": style.style_id,
                        },
                    )
                )

        logger.info(f"{len(tasks)} style tasks")
        return tasks

    def create_task_for_parse_wides(self, link_data: list[StartLinkData]) -> list:
        tasks = []

        for result in link_data:
            for wide in result.wides:
                if wide.selected:
                    continue

                tasks.append(
                    self.client.get(
                        url=QUICKVIEW_URL.format(pid=result.pid),
                        params={
                            f"dwvar_{result.pid}_style": result.selected_style_id,
                            f"dwvar_{result.pid}_width": wide.title,
                        },
                    )
                )

        logger.info(f"{len(tasks)} wide tasks")
        return tasks