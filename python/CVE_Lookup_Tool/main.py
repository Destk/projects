import requests
import json
import re

class LookupCVE:
    def __init__(self, name_cve):
        self.url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
        self.cve = name_cve
        
    def request_cve(self):
        payload = {'cveId' : self.cve}
        self.r = requests.get(self.url,params=payload)
        if self.r.status_code == 200:
            self.output(self.r.json()) 
        else:
            print("Такой уязвимости не было найдено")
        
    def output(self,data):
        cvss_l = ['cvssMetricV40', 'cvssMetricV31',
        'cvssMetricV30', 'cvssMetricV2']
        t_cvss = ""
        cvss = None
        for i in cvss_l:
            if i in data['vulnerabilities'][0]['cve']['metrics']:
                cvss = data['vulnerabilities'][0]['cve']['metrics'][i]
                t_cvss = i
                break
        match t_cvss:
            case "cvssMetricV40":
                date = data['vulnerabilities'][0]['cve']
                info = cvss[0]['cvssData']
                baseSeverity = info.get('baseSeverity')
                attackVector = info.get('attackVector')
                attackComplexity = info.get('attackComplexity')
                privilegesRequired = info.get('privilegesRequired')
                userInteraction = info.get('userInteraction')
                scope = info.get('scope')
            case "cvssMetricV30" | "cvssMetricV31" :
                date = data['vulnerabilities'][0]['cve']
                info = cvss[0]['cvssData']
                baseSeverity = info.get('baseSeverity')
                attackVector = info.get('attackVector')
                attackComplexity = info.get('attackComplexity')
                privilegesRequired = info.get('privilegesRequired')
                userInteraction = info.get('userInteraction')
                scope = info.get('scope')
            case "cvssMetricV2":
                date = data['vulnerabilities'][0]['cve']
                info = cvss[0]['cvssData']
                attackVector = info['accessVector']
                attackComplexity = info['accessComplexity']
                baseSeverity = cvss[0]['baseSeverity']
                privilegesRequired = info['authentication']
                userInteraction = cvss[0]['userInteractionRequired']
                baseScore = info['baseScore']
                scope = None
        print(f"Поиск уязвимости {self.cve} по базе NVD, выдал: ", f'Стандарт - {t_cvss}, 'f'Описание - {date['descriptions'][0]['value']}', f'Оценка уязвимсоти - {info['baseScore']}', f'Уровень критичности - {baseSeverity}', f'Вектор атаки - {attackVector}', f'Сложность атаки - {attackComplexity}', f'Необходимые привилегии - {privilegesRequired}', f'Необходимость участия пользователя - {userInteraction}', f'Изменение области воздействия - {scope}', f'Дата публикации - {date['published']}', f'Тип программной слабости - {data['vulnerabilities'][0]['cve']['weaknesses'][0]['description'][0]['value']}',sep='\n')

def work():
    stop = 'y'
    while(stop.lower() == 'y'):            
        CVE = input("Введите CVE: ")
        retxt = r"CVE-([2][0](([0-1][0-9])|([2][0-6]))|([1][9][9][9]))-\d{4,}$"
        if re.fullmatch(retxt, CVE.upper()) != None:
            lookup1 = LookupCVE(CVE.upper())
            lookup1.request_cve()
        else:
            print("Введенная уязвимость ненайдена, попробуйте снова")
        stop = input("Продолжить? (Y/n): ")

def main():
    print("Программа по поиску CVE")
    work()
    
if __name__ == "__main__":
    main()
