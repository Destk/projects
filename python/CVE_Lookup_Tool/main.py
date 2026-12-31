from pathlib import Path
import requests
import json
import re

class LookupCVE:
    def __init__(self, name_cve):
        self.url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
        self.cve = name_cve
        
    def request_cve(self):
        try:
            payload = {'cveId' : self.cve}
            timeout = 10.0
            try:
                r = requests.get(self.url,params=payload,timeout=timeout)
                r.raise_for_status()
                data = r.json()
            except requests.exceptions.ConnectionError:
                print('Отсутсвует соединение с интернетом!')
                return
            except requests.Timeout:
                print('Привышено время ожидания ответа!')
                return
            except requests.HTTPError as err:
                code = err.response.status_code if err.response is not None else None
                if code == 400:
                    print("Плохой запрос!")
                    return
                if code == 404:
                    print("Ресурс не найден!")
                    return
                elif code == 403:
                    print("Отказано в доступе!")
                    return
                elif code == 429:
                    print('Много запросов!')
                    return
                elif code is not None and 500 <= code <= 600:
                    print(f'Внутрення ошибка сервера {code}!')
                    return
                else:
                    print(f'Ошибка HTTP: {code}')
                    return
            except requests.RequestException as err:
                print(f'Сетевая ошибка {err}!')
                return
            except ValueError:
                print('Ответ не является json')
                return
            if data.get('totalResults') != 0 and data.get('vulnerabilities'):
                self.output(data) 
            else:
                print("Такой уязвимости не было найдено!")
                return
        except KeyboardInterrupt:
            print("\nТекущий запрос отменён (Cntrl + C)")
            return
        
    def output(self,data):
        if data['resultsPerPage'] == 0:
            print("Результат пуст!")
            return
        cvss_l = ['cvssMetricV40', 'cvssMetricV31',
        'cvssMetricV30', 'cvssMetricV2']
        t_cvss = ""
        cvss = None
        cve_item = data['vulnerabilities'][0]['cve']
        for i in cvss_l:
            if i in data['vulnerabilities'][0]['cve']['metrics']:
                cvss = data['vulnerabilities'][0]['cve']['metrics'][i]
                t_cvss = i
                break
        match t_cvss:
            case "cvssMetricV40":
                date = cve_item
                info = cvss[0]['cvssData']
                baseSeverity = info.get('baseSeverity')
                baseScore = info.get('baseScore')
                attackVector = info.get('attackVector')
                attackComplexity = info.get('attackComplexity')
                privilegesRequired = info.get('privilegesRequired')
                userInteraction = info.get('userInteraction')
                scope = info.get('scope')
            case "cvssMetricV30" | "cvssMetricV31" :
                date = cve_item 
                info = cvss[0]['cvssData']
                baseSeverity = info.get('baseSeverity')
                baseScore = info.get('baseScore')
                attackVector = info.get('attackVector')
                attackComplexity = info.get('attackComplexity')
                privilegesRequired = info.get('privilegesRequired')
                userInteraction = info.get('userInteraction')
                scope = info.get('scope')
            case "cvssMetricV2":
                date = cve_item
                info = cvss[0]['cvssData']
                attackVector = info['accessVector']
                attackComplexity = info['accessComplexity']
                baseSeverity = cvss[0].get('baseSeverity')
                privilegesRequired = info['authentication']
                userInteraction = cvss[0].get('userInteractionRequired')
                baseScore = info.get('baseScore')
                scope = None
            case _:
                date = cve_item
                baseScore = None
                baseSeverity = None
                attackComplexity = None
                attackVector = None
                privilegesRequired = None
                userInteraction = None
                scope = None

        weaknesses = cve_item.get('weaknesses')
        if weaknesses:
            cwe = weaknesses[0]['description'][0]['value']
        else:
            cwe = "Не указано"

        res_out = [f"Поиск уязвимости {self.cve} по базе NVD, выдал: ", f'Стандарт - {t_cvss}',f'Описание - {date['descriptions'][0]['value']}', f'Оценка уязвимсоти - {baseScore}', f'Уровень критичности - {baseSeverity}', f'Вектор атаки - {attackVector}', f'Сложность атаки - {attackComplexity}', f'Необходимые привилегии - {privilegesRequired}', f'Необходимость участия пользователя - {userInteraction}', f'Изменение области воздействия - {scope}', f'Дата публикации - {date['published']}', f'Тип программной слабости - {cwe}']

        for i in res_out:
            print(i, sep='\n')
        q = input('Сохранить результат поисков в json?: (Y/n) ')
        if (q.upper() == 'Y'):
            self.save_json(res_out)

    def save_json(self, t : list):
        save = json.dumps(t,ensure_ascii=False, indent=4)
        p = Path('./save_request_cve.json').exists()
        if p == False:
            with open("save_request_cve.json", 'w', encoding="utf-8") as f:
                f.write(save)
        else:
            c = 1
            while Path(f'./save_request_cve({c}).json').exists():
                c+=1
            with open(f"save_request_cve({c}).json", 'w') as f:
                f.write(save)
        print('Файл успешно сохранён')

def work():
    stop = 'y'
    try:
        while(stop.lower() == 'y'):          
            try:
                CVE = input("Введите CVE: ")
            except KeyboardInterrupt:
                print("\nПрограмма срочно завершилась по сигналу (Cntrl + C)")
                break
            retxt = r"CVE-([2][0](([0-1][0-9])|([2][0-7]))|([1][9][9][9]))-\d{4,}$"
            if re.fullmatch(retxt, CVE.upper()) != None:
                lookup1 = LookupCVE(CVE.upper())
                lookup1.request_cve()
            else:
                print("Введенная уязвимость ненайдена, попробуйте снова")
            stop = input("Продолжить? (Y/n): ")
    except KeyboardInterrupt:
            print("\nПрограмма срочно завершилась по сигналу (Cntrl + C)")
            return

def main():
    print("Программа по поиску CVE")
    work()
    
if __name__ == "__main__":
    main()
