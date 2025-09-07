# Интеграционные гайды для Персонального Тренд-Анализатора

Эта документация содержит руководства по интеграции API в различные системы и платформы.

## 📋 Содержание

1. [n8n Workflow Integration](#n8n-workflow-integration)
2. [Zapier Integration](#zapier-integration)
3. [Make.com (Integromat) Integration](#makecom-integromat-integration)
4. [Python Client](#python-client)
5. [JavaScript/Node.js Client](#javascriptnodejs-client)
6. [Google Sheets Integration](#google-sheets-integration)
7. [Power BI Integration](#power-bi-integration)
8. [Webhook Integration](#webhook-integration)
9. [Мониторинг и алерты](#мониторинг-и-алерты)

---

## 🔧 n8n Workflow Integration

### Базовая настройка

**1. Добавьте HTTP Request Node**

```json
{
  "node": "HTTP Request",
  "parameters": {
    "method": "POST",
    "url": "http://your-server:8000/api/v1/analyze",
    "authentication": "none",
    "requestFormat": "json",
    "jsonParameters": {
      "person_name": "{{ $json.person_name }}",
      "geo": "{{ $json.geo || 'US' }}",
      "timeframe": "{{ $json.timeframe || 'today 12-m' }}"
    },
    "options": {
      "timeout": 120000,
      "redirect": {
        "redirect": {}
      }
    }
  }
}
```

**2. Пример workflow для анализа списка персон**

```json
{
  "name": "Trends Analysis Workflow",
  "nodes": [
    {
      "parameters": {
        "values": {
          "string": [
            {
              "name": "person_name",
              "value": "Elon Musk"
            },
            {
              "name": "geo",
              "value": "US"
            }
          ]
        }
      },
      "name": "Set Person Data",
      "type": "n8n-nodes-base.set",
      "position": [240, 300]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://localhost:8000/api/v1/analyze",
        "jsonParameters": {
          "person_name": "={{ $node['Set Person Data'].json['person_name'] }}",
          "geo": "={{ $node['Set Person Data'].json['geo'] }}",
          "timeframe": "today 12-m"
        },
        "options": {
          "timeout": 120000
        }
      },
      "name": "Analyze Trends",
      "type": "n8n-nodes-base.httpRequest",
      "position": [460, 300]
    },
    {
      "parameters": {
        "conditions": {
          "string": [
            {
              "value1": "={{ $node['Analyze Trends'].json['status'] }}",
              "operation": "equal",
              "value2": "ok"
            }
          ]
        }
      },
      "name": "Check Success",
      "type": "n8n-nodes-base.if",
      "position": [680, 300]
    },
    {
      "parameters": {
        "values": {
          "string": [
            {
              "name": "person",
              "value": "={{ $node['Analyze Trends'].json['person_name'] }}"
            },
            {
              "name": "trend_direction",
              "value": "={{ $node['Analyze Trends'].json['metrics']['trend_direction'] }}"
            },
            {
              "name": "average_interest",
              "value": "={{ $node['Analyze Trends'].json['metrics']['average_interest'] }}"
            }
          ]
        }
      },
      "name": "Format Results",
      "type": "n8n-nodes-base.set",
      "position": [900, 200]
    }
  ],
  "connections": {
    "Set Person Data": {
      "main": [
        [
          {
            "node": "Analyze Trends",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Analyze Trends": {
      "main": [
        [
          {
            "node": "Check Success",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Check Success": {
      "main": [
        [
          {
            "node": "Format Results",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  }
}
```

**3. Обработка ошибок в n8n**

```json
{
  "parameters": {
    "conditions": {
      "string": [
        {
          "value1": "={{ $node['Analyze Trends'].json['status'] }}",
          "operation": "equal",
          "value2": "error"
        }
      ]
    }
  },
  "name": "Error Handler",
  "type": "n8n-nodes-base.if",
  "position": [680, 400]
}
```

**4. Пакетный анализ в n8n**

```json
{
  "parameters": {
    "method": "POST",
    "url": "http://localhost:8000/api/v1/analyze/batch",
    "jsonParameters": {
      "person_names": [
        "Elon Musk",
        "Jeff Bezos", 
        "Bill Gates"
      ],
      "geo": "US",
      "timeframe": "today 12-m"
    },
    "options": {
      "timeout": 300000
    }
  },
  "name": "Batch Analysis",
  "type": "n8n-nodes-base.httpRequest"
}
```

---

## ⚡ Zapier Integration

### HTTP Request Setup

**1. Trigger Setup**
- App: Webhooks by Zapier
- Event: Catch Hook
- Webhook URL: `https://hooks.zapier.com/hooks/catch/xxx/yyy/`

**2. Action Setup**
- App: Webhooks by Zapier
- Event: POST
- URL: `http://your-server:8000/api/v1/analyze`
- Payload Type: JSON

**Request Body:**
```json
{
  "person_name": "{{inputData.person_name}}",
  "geo": "{{inputData.geo}}",
  "timeframe": "{{inputData.timeframe}}"
}
```

**3. Запуск через webhook**

```bash
curl -X POST "https://hooks.zapier.com/hooks/catch/xxx/yyy/" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Elon Musk",
    "geo": "US",
    "timeframe": "today 12-m"
  }'
```

---

## 🔄 Make.com (Integromat) Integration

### Scenario Setup

**1. HTTP Module Configuration**

```json
{
  "url": "http://your-server:8000/api/v1/analyze",
  "method": "POST",
  "headers": [
    {
      "name": "Content-Type",
      "value": "application/json"
    }
  ],
  "body": {
    "person_name": "{{1.person_name}}",
    "geo": "{{1.geo}}",
    "timeframe": "{{1.timeframe}}"
  },
  "timeout": 120
}
```

**2. Data Structure**

```json
{
  "person_name": "text",
  "status": "text", 
  "execution_time": "number",
  "metrics": {
    "average_interest": "number",
    "max_interest": "number", 
    "min_interest": "number",
    "trend_direction": "text",
    "data_points": "number"
  },
  "data": "array",
  "error_message": "text"
}
```

**3. Error Handling**

```json
{
  "condition": "{{2.status}} = error",
  "actions": [
    {
      "type": "send_email",
      "to": "admin@company.com",
      "subject": "Trends Analysis Error",
      "body": "Error analyzing {{2.person_name}}: {{2.error_message}}"
    }
  ]
}
```

---

## 🐍 Python Client

### Синхронный клиент

```python
import requests
import json
from typing import Dict, List, Optional
from dataclasses import dataclass
import time


@dataclass
class TrendsAnalysisResult:
    person_name: str
    status: str
    execution_time: float
    metrics: Optional[Dict] = None
    data: Optional[List[int]] = None
    error_message: Optional[str] = None


class TrendsAnalyzerClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'TrendsAnalyzer-Python-Client/1.0'
        })
    
    def health_check(self) -> Dict:
        """Проверка состояния сервиса"""
        response = self.session.get(f"{self.base_url}/api/v1/health")
        response.raise_for_status()
        return response.json()
    
    def get_status(self) -> Dict:
        """Получение статистики сервиса"""
        response = self.session.get(f"{self.base_url}/api/v1/status") 
        response.raise_for_status()
        return response.json()
    
    def analyze_person(
        self, 
        person_name: str,
        geo: str = "",
        timeframe: str = "today 12-m"
    ) -> TrendsAnalysisResult:
        """Анализ одной персоны"""
        payload = {
            "person_name": person_name,
            "geo": geo,
            "timeframe": timeframe
        }
        
        response = self.session.post(
            f"{self.base_url}/api/v1/analyze",
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        
        data = response.json()
        return TrendsAnalysisResult(**data)
    
    def analyze_batch(
        self,
        person_names: List[str],
        geo: str = "",
        timeframe: str = "today 12-m"
    ) -> List[TrendsAnalysisResult]:
        """Пакетный анализ персон"""
        if len(person_names) > 10:
            raise ValueError("Максимум 10 персон за запрос")
        
        payload = {
            "person_names": person_names,
            "geo": geo,
            "timeframe": timeframe
        }
        
        response = self.session.post(
            f"{self.base_url}/api/v1/analyze/batch",
            json=payload,
            timeout=300
        )
        response.raise_for_status()
        
        results = response.json()
        return [TrendsAnalysisResult(**result) for result in results]
    
    def clear_cache(self) -> Dict:
        """Очистка кэша"""
        response = self.session.post(f"{self.base_url}/api/v1/cache/clear")
        response.raise_for_status()
        return response.json()


# Примеры использования
if __name__ == "__main__":
    client = TrendsAnalyzerClient("http://localhost:8000")
    
    # Проверка здоровья
    health = client.health_check()
    print(f"Service status: {health['status']}")
    
    # Анализ одной персоны
    result = client.analyze_person("Elon Musk", geo="US")
    print(f"Анализ {result.person_name}: {result.status}")
    
    if result.status == "ok":
        print(f"Средняя популярность: {result.metrics['average_interest']}")
        print(f"Направление тренда: {result.metrics['trend_direction']}")
    
    # Пакетный анализ
    batch_results = client.analyze_batch(
        ["Elon Musk", "Jeff Bezos", "Bill Gates"],
        geo="US"
    )
    
    for result in batch_results:
        print(f"{result.person_name}: {result.status}")
```

### Асинхронный клиент

```python
import aiohttp
import asyncio
from typing import Dict, List


class AsyncTrendsAnalyzerClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'TrendsAnalyzer-AsyncPython-Client/1.0'
        }
    
    async def analyze_person(
        self,
        session: aiohttp.ClientSession,
        person_name: str,
        geo: str = "",
        timeframe: str = "today 12-m"
    ) -> Dict:
        """Асинхронный анализ персоны"""
        payload = {
            "person_name": person_name,
            "geo": geo,
            "timeframe": timeframe
        }
        
        async with session.post(
            f"{self.base_url}/api/v1/analyze",
            json=payload,
            headers=self.headers,
            timeout=aiohttp.ClientTimeout(total=120)
        ) as response:
            response.raise_for_status()
            return await response.json()
    
    async def analyze_multiple_concurrent(
        self,
        persons: List[Dict[str, str]]
    ) -> List[Dict]:
        """Параллельный анализ нескольких персон"""
        async with aiohttp.ClientSession() as session:
            tasks = [
                self.analyze_person(
                    session,
                    person['name'],
                    person.get('geo', ''),
                    person.get('timeframe', 'today 12-m')
                )
                for person in persons
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Обработка ошибок
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append({
                        'person_name': persons[i]['name'],
                        'status': 'error',
                        'error_message': str(result)
                    })
                else:
                    processed_results.append(result)
            
            return processed_results


# Пример использования
async def main():
    client = AsyncTrendsAnalyzerClient()
    
    persons = [
        {'name': 'Elon Musk', 'geo': 'US'},
        {'name': 'Jeff Bezos', 'geo': 'US'},
        {'name': 'Bill Gates', 'geo': 'US'}
    ]
    
    results = await client.analyze_multiple_concurrent(persons)
    
    for result in results:
        print(f"{result['person_name']}: {result['status']}")

# Запуск
# asyncio.run(main())
```

---

## 🌐 JavaScript/Node.js Client

### Node.js клиент

```javascript
const axios = require('axios');

class TrendsAnalyzerClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.client = axios.create({
            baseURL: this.baseUrl,
            timeout: 120000,
            headers: {
                'Content-Type': 'application/json',
                'User-Agent': 'TrendsAnalyzer-Node-Client/1.0'
            }
        });
    }

    async healthCheck() {
        try {
            const response = await this.client.get('/api/v1/health');
            return response.data;
        } catch (error) {
            throw new Error(`Health check failed: ${error.message}`);
        }
    }

    async analyzePerson(personName, geo = '', timeframe = 'today 12-m') {
        try {
            const response = await this.client.post('/api/v1/analyze', {
                person_name: personName,
                geo: geo,
                timeframe: timeframe
            });
            return response.data;
        } catch (error) {
            if (error.response) {
                throw new Error(`Analysis failed: ${error.response.data.message || error.response.statusText}`);
            }
            throw new Error(`Network error: ${error.message}`);
        }
    }

    async analyzeBatch(personNames, geo = '', timeframe = 'today 12-m') {
        if (personNames.length > 10) {
            throw new Error('Maximum 10 persons per batch request');
        }

        try {
            const response = await this.client.post('/api/v1/analyze/batch', {
                person_names: personNames,
                geo: geo,
                timeframe: timeframe
            });
            return response.data;
        } catch (error) {
            if (error.response) {
                throw new Error(`Batch analysis failed: ${error.response.data.message || error.response.statusText}`);
            }
            throw new Error(`Network error: ${error.message}`);
        }
    }

    async clearCache() {
        try {
            const response = await this.client.post('/api/v1/cache/clear');
            return response.data;
        } catch (error) {
            throw new Error(`Cache clear failed: ${error.message}`);
        }
    }
}

// Примеры использования
async function examples() {
    const client = new TrendsAnalyzerClient();

    try {
        // Health check
        const health = await client.healthCheck();
        console.log('Service status:', health.status);

        // Single analysis
        const result = await client.analyzePerson('Elon Musk', 'US');
        console.log(`Analysis for ${result.person_name}: ${result.status}`);
        
        if (result.status === 'ok') {
            console.log(`Average interest: ${result.metrics.average_interest}`);
            console.log(`Trend direction: ${result.metrics.trend_direction}`);
        }

        // Batch analysis
        const batchResults = await client.analyzeBatch([
            'Elon Musk',
            'Jeff Bezos',
            'Bill Gates'
        ], 'US');

        batchResults.forEach(result => {
            console.log(`${result.person_name}: ${result.status}`);
        });

    } catch (error) {
        console.error('Error:', error.message);
    }
}

module.exports = TrendsAnalyzerClient;
```

### Frontend JavaScript клиент

```javascript
class TrendsAnalyzerWebClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl.replace(/\/$/, '');
    }

    async makeRequest(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => null);
                throw new Error(
                    errorData?.message || 
                    `HTTP ${response.status}: ${response.statusText}`
                );
            }

            return await response.json();
        } catch (error) {
            if (error.name === 'TypeError' && error.message.includes('Failed to fetch')) {
                throw new Error('Network error: Unable to connect to the server');
            }
            throw error;
        }
    }

    async analyzePerson(personName, geo = '', timeframe = 'today 12-m') {
        return await this.makeRequest('/api/v1/analyze', {
            method: 'POST',
            body: JSON.stringify({
                person_name: personName,
                geo: geo,
                timeframe: timeframe
            })
        });
    }

    async analyzeBatch(personNames, geo = '', timeframe = 'today 12-m') {
        if (personNames.length > 10) {
            throw new Error('Maximum 10 persons per batch request');
        }

        return await this.makeRequest('/api/v1/analyze/batch', {
            method: 'POST',
            body: JSON.stringify({
                person_names: personNames,
                geo: geo,
                timeframe: timeframe
            })
        });
    }

    async healthCheck() {
        return await this.makeRequest('/api/v1/health');
    }
}

// Пример использования в браузере
const trendsClient = new TrendsAnalyzerWebClient();

document.getElementById('analyzeButton').addEventListener('click', async () => {
    const personName = document.getElementById('personName').value;
    const resultDiv = document.getElementById('result');
    
    try {
        resultDiv.innerHTML = 'Analyzing...';
        
        const result = await trendsClient.analyzePerson(personName, 'US');
        
        if (result.status === 'ok') {
            resultDiv.innerHTML = `
                <h3>Results for ${result.person_name}</h3>
                <p>Average Interest: ${result.metrics.average_interest}</p>
                <p>Trend Direction: ${result.metrics.trend_direction}</p>
                <p>Execution Time: ${result.execution_time}s</p>
            `;
        } else {
            resultDiv.innerHTML = `<p>Analysis failed: ${result.error_message}</p>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<p>Error: ${error.message}</p>`;
    }
});
```

---

## 📊 Google Sheets Integration

### Google Apps Script

```javascript
function analyzeTrendsForSheet() {
  const API_BASE_URL = 'http://your-server:8000';
  
  // Получаем активный лист
  const sheet = SpreadsheetApp.getActiveSheet();
  const lastRow = sheet.getLastRow();
  
  // Предполагается, что имена персон в столбце A, начиная со строки 2
  const personNames = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
  
  // Заголовки для результатов
  sheet.getRange(1, 2).setValue('Status');
  sheet.getRange(1, 3).setValue('Average Interest');
  sheet.getRange(1, 4).setValue('Trend Direction');
  sheet.getRange(1, 5).setValue('Execution Time');
  
  for (let i = 0; i < personNames.length; i++) {
    const personName = personNames[i][0];
    
    if (!personName) continue;
    
    try {
      const result = analyzePerson(API_BASE_URL, personName, 'US');
      
      // Записываем результаты
      const row = i + 2;
      sheet.getRange(row, 2).setValue(result.status);
      
      if (result.status === 'ok') {
        sheet.getRange(row, 3).setValue(result.metrics.average_interest);
        sheet.getRange(row, 4).setValue(result.metrics.trend_direction);
        sheet.getRange(row, 5).setValue(result.execution_time);
      } else {
        sheet.getRange(row, 3).setValue('N/A');
        sheet.getRange(row, 4).setValue(result.error_message || 'Error');
        sheet.getRange(row, 5).setValue(result.execution_time || 0);
      }
      
      // Небольшая задержка между запросами
      Utilities.sleep(1000);
      
    } catch (error) {
      // Обработка ошибок
      const row = i + 2;
      sheet.getRange(row, 2).setValue('Error');
      sheet.getRange(row, 4).setValue(error.toString());
    }
  }
}

function analyzePerson(baseUrl, personName, geo) {
  const url = `${baseUrl}/api/v1/analyze`;
  
  const payload = {
    person_name: personName,
    geo: geo,
    timeframe: 'today 12-m'
  };
  
  const options = {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    payload: JSON.stringify(payload)
  };
  
  const response = UrlFetchApp.fetch(url, options);
  
  if (response.getResponseCode() !== 200) {
    throw new Error(`HTTP ${response.getResponseCode()}: ${response.getContentText()}`);
  }
  
  return JSON.parse(response.getContentText());
}

// Функция для создания меню
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu('Trends Analyzer')
    .addItem('Analyze All Persons', 'analyzeTrendsForSheet')
    .addItem('Check API Health', 'checkApiHealth')
    .addToUi();
}

function checkApiHealth() {
  const API_BASE_URL = 'http://your-server:8000';
  
  try {
    const response = UrlFetchApp.fetch(`${API_BASE_URL}/api/v1/health`);
    const data = JSON.parse(response.getContentText());
    
    SpreadsheetApp.getUi().alert(
      'API Health Check',
      `Status: ${data.status}\nService: ${data.service}\nVersion: ${data.version}`,
      SpreadsheetApp.getUi().ButtonSet.OK
    );
  } catch (error) {
    SpreadsheetApp.getUi().alert(
      'API Health Check Failed',
      error.toString(),
      SpreadsheetApp.getUi().ButtonSet.OK
    );
  }
}
```

---

## 📈 Power BI Integration

### Power Query M Script

```m
let
    AnalyzePerson = (PersonName as text, Geo as text, Timeframe as text) =>
    let
        BaseUrl = "http://your-server:8000",
        RequestBody = Json.FromValue([
            person_name = PersonName,
            geo = Geo,
            timeframe = Timeframe
        ]),
        
        Response = Web.Contents(
            BaseUrl & "/api/v1/analyze",
            [
                Headers = [
                    #"Content-Type" = "application/json"
                ],
                Content = RequestBody,
                Timeout = #duration(0, 2, 0, 0) // 2 minutes timeout
            ]
        ),
        
        JsonResponse = Json.Document(Response),
        
        // Преобразуем в таблицу
        ResultTable = Table.FromRecords({[
            PersonName = JsonResponse[person_name],
            Status = JsonResponse[status],
            ExecutionTime = JsonResponse[execution_time],
            AverageInterest = if JsonResponse[status] = "ok" 
                            then JsonResponse[metrics][average_interest] 
                            else null,
            TrendDirection = if JsonResponse[status] = "ok" 
                           then JsonResponse[metrics][trend_direction] 
                           else null,
            MaxInterest = if JsonResponse[status] = "ok" 
                        then JsonResponse[metrics][max_interest] 
                        else null,
            MinInterest = if JsonResponse[status] = "ok" 
                        then JsonResponse[metrics][min_interest] 
                        else null,
            DataPoints = if JsonResponse[status] = "ok" 
                       then JsonResponse[metrics][data_points] 
                       else null,
            ErrorMessage = JsonResponse[error_message]
        ]})
    in
        ResultTable,

    // Функция для пакетного анализа
    AnalyzeBatch = (PersonList as list, Geo as text, Timeframe as text) =>
    let
        BaseUrl = "http://your-server:8000",
        RequestBody = Json.FromValue([
            person_names = PersonList,
            geo = Geo,
            timeframe = Timeframe
        ]),
        
        Response = Web.Contents(
            BaseUrl & "/api/v1/analyze/batch",
            [
                Headers = [
                    #"Content-Type" = "application/json"
                ],
                Content = RequestBody,
                Timeout = #duration(0, 10, 0, 0) // 10 minutes timeout
            ]
        ),
        
        JsonResponse = Json.Document(Response),
        
        // Преобразуем список результатов в таблицу
        ConvertToTable = List.Transform(JsonResponse, each [
            PersonName = [person_name],
            Status = [status],
            ExecutionTime = [execution_time],
            AverageInterest = if [status] = "ok" then [metrics][average_interest] else null,
            TrendDirection = if [status] = "ok" then [metrics][trend_direction] else null,
            MaxInterest = if [status] = "ok" then [metrics][max_interest] else null,
            MinInterest = if [status] = "ok" then [metrics][min_interest] else null,
            DataPoints = if [status] = "ok" then [metrics][data_points] else null,
            ErrorMessage = [error_message]
        ]),
        
        ResultTable = Table.FromRecords(ConvertToTable)
    in
        ResultTable

in
    [
        AnalyzePerson = AnalyzePerson,
        AnalyzeBatch = AnalyzeBatch
    ]
```

### Использование в Power BI

1. **Создайте новый запрос** в Power Query Editor
2. **Вставьте M script** выше
3. **Создайте таблицу с персонами** для анализа
4. **Используйте функции** для получения данных:

```m
// Пример использования
let
    PersonList = {"Elon Musk", "Jeff Bezos", "Bill Gates"},
    Results = TrendsAnalyzer[AnalyzeBatch](PersonList, "US", "today 12-m")
in
    Results
```

---

## 🔔 Webhook Integration

### Настройка webhook сервера

```python
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

TRENDS_API_URL = "http://localhost:8000"

@app.route('/webhook/analyze', methods=['POST'])
def webhook_analyze():
    """Webhook для получения запросов на анализ"""
    try:
        data = request.get_json()
        
        # Валидация входных данных
        if 'person_name' not in data:
            return jsonify({'error': 'person_name is required'}), 400
        
        # Подготовка запроса к API
        payload = {
            'person_name': data['person_name'],
            'geo': data.get('geo', ''),
            'timeframe': data.get('timeframe', 'today 12-m')
        }
        
        # Вызов API анализа
        response = requests.post(
            f"{TRENDS_API_URL}/api/v1/analyze",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            
            # Отправка результата через webhook (если указан callback_url)
            if 'callback_url' in data:
                send_callback(data['callback_url'], result)
            
            return jsonify(result)
        else:
            return jsonify({
                'error': 'Analysis failed',
                'details': response.text
            }), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def send_callback(callback_url, data):
    """Отправка результата через callback"""
    try:
        requests.post(
            callback_url,
            json=data,
            timeout=30,
            headers={'Content-Type': 'application/json'}
        )
    except Exception as e:
        print(f"Callback failed: {e}")

@app.route('/webhook/batch', methods=['POST'])
def webhook_batch_analyze():
    """Webhook для пакетного анализа"""
    try:
        data = request.get_json()
        
        if 'person_names' not in data:
            return jsonify({'error': 'person_names is required'}), 400
        
        payload = {
            'person_names': data['person_names'],
            'geo': data.get('geo', ''),
            'timeframe': data.get('timeframe', 'today 12-m')
        }
        
        response = requests.post(
            f"{TRENDS_API_URL}/api/v1/analyze/batch",
            json=payload,
            timeout=300
        )
        
        if response.status_code == 200:
            result = response.json()
            
            if 'callback_url' in data:
                send_callback(data['callback_url'], result)
            
            return jsonify(result)
        else:
            return jsonify({
                'error': 'Batch analysis failed',
                'details': response.text
            }), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

### Использование webhook

```bash
# Анализ одной персоны
curl -X POST "http://your-webhook-server:5000/webhook/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Elon Musk",
    "geo": "US",
    "callback_url": "https://your-app.com/callback"
  }'

# Пакетный анализ
curl -X POST "http://your-webhook-server:5000/webhook/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "person_names": ["Elon Musk", "Jeff Bezos"],
    "geo": "US",
    "callback_url": "https://your-app.com/callback"
  }'
```

---

## 📊 Мониторинг и алерты

### Monitoring Script

```python
import requests
import smtplib
import time
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from datetime import datetime
import logging

class TrendsAPIMonitor:
    def __init__(self, api_url, email_config=None):
        self.api_url = api_url
        self.email_config = email_config
        self.logger = self._setup_logging()
    
    def _setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trends_monitor.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def check_health(self):
        """Проверка здоровья API"""
        try:
            response = requests.get(
                f"{self.api_url}/api/v1/health",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'healthy':
                    self.logger.info("API is healthy")
                    return True, "API is healthy"
                else:
                    message = f"API is unhealthy: {data.get('checks', {})}"
                    self.logger.warning(message)
                    return False, message
            else:
                message = f"Health check failed: HTTP {response.status_code}"
                self.logger.error(message)
                return False, message
                
        except Exception as e:
            message = f"Health check error: {str(e)}"
            self.logger.error(message)
            return False, message
    
    def test_analysis(self):
        """Тест базового анализа"""
        try:
            response = requests.post(
                f"{self.api_url}/api/v1/analyze",
                json={
                    "person_name": "Test Person",
                    "geo": "US",
                    "timeframe": "today 1-m"
                },
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                execution_time = data.get('execution_time', 0)
                
                if execution_time > 90:  # Больше 90 секунд
                    message = f"Analysis too slow: {execution_time}s"
                    self.logger.warning(message)
                    return False, message
                
                self.logger.info(f"Analysis test passed: {execution_time}s")
                return True, f"Analysis completed in {execution_time}s"
            else:
                message = f"Analysis test failed: HTTP {response.status_code}"
                self.logger.error(message)
                return False, message
                
        except Exception as e:
            message = f"Analysis test error: {str(e)}"
            self.logger.error(message)
            return False, message
    
    def send_alert(self, subject, message):
        """Отправка email уведомления"""
        if not self.email_config:
            return
        
        try:
            msg = MimeMultipart()
            msg['From'] = self.email_config['from']
            msg['To'] = self.email_config['to']
            msg['Subject'] = subject
            
            msg.attach(MimeText(message, 'plain'))
            
            server = smtplib.SMTP(
                self.email_config['smtp_host'],
                self.email_config['smtp_port']
            )
            server.starttls()
            server.login(
                self.email_config['username'],
                self.email_config['password']
            )
            
            text = msg.as_string()
            server.sendmail(
                self.email_config['from'],
                self.email_config['to'],
                text
            )
            server.quit()
            
            self.logger.info("Alert email sent")
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
    
    def run_monitoring(self, interval=300):  # 5 минут
        """Запуск мониторинга"""
        self.logger.info("Starting API monitoring")
        
        consecutive_failures = 0
        
        while True:
            try:
                # Проверка здоровья
                health_ok, health_msg = self.check_health()
                
                # Тест анализа (только если API здоров)
                analysis_ok, analysis_msg = True, "Skipped"
                if health_ok:
                    analysis_ok, analysis_msg = self.test_analysis()
                
                # Логирование результатов
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                status = "OK" if health_ok and analysis_ok else "FAILED"
                
                self.logger.info(
                    f"[{timestamp}] Status: {status} | "
                    f"Health: {health_msg} | Analysis: {analysis_msg}"
                )
                
                # Управление алертами
                if not (health_ok and analysis_ok):
                    consecutive_failures += 1
                    
                    if consecutive_failures >= 3:  # 3 неудачи подряд
                        self.send_alert(
                            "🚨 Trends API Alert",
                            f"API has failed {consecutive_failures} consecutive checks\n"
                            f"Health: {health_msg}\n"
                            f"Analysis: {analysis_msg}\n"
                            f"Time: {timestamp}"
                        )
                else:
                    if consecutive_failures >= 3:  # Восстановление после алерта
                        self.send_alert(
                            "✅ Trends API Recovered",
                            f"API has recovered after {consecutive_failures} failures\n"
                            f"Time: {timestamp}"
                        )
                    consecutive_failures = 0
                
                time.sleep(interval)
                
            except KeyboardInterrupt:
                self.logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
                time.sleep(60)  # Подождать минуту при ошибке


# Конфигурация и запуск
if __name__ == "__main__":
    email_config = {
        'smtp_host': 'smtp.gmail.com',
        'smtp_port': 587,
        'username': 'your-email@gmail.com',
        'password': 'your-app-password',
        'from': 'your-email@gmail.com',
        'to': 'admin@company.com'
    }
    
    monitor = TrendsAPIMonitor(
        api_url="http://localhost:8000",
        email_config=email_config
    )
    
    # Запуск мониторинга каждые 5 минут
    monitor.run_monitoring(interval=300)
```

### Grafana Dashboard

```json
{
  "dashboard": {
    "title": "Trends Analyzer API Monitoring",
    "panels": [
      {
        "title": "API Health Status",
        "type": "stat",
        "targets": [
          {
            "expr": "trends_api_health_status",
            "legendFormat": "Health Status"
          }
        ]
      },
      {
        "title": "Response Time",
        "type": "graph", 
        "targets": [
          {
            "expr": "trends_api_response_time",
            "legendFormat": "Response Time (s)"
          }
        ]
      },
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(trends_api_requests_total[5m])",
            "legendFormat": "Requests/sec"
          }
        ]
      },
      {
        "title": "Error Rate", 
        "type": "graph",
        "targets": [
          {
            "expr": "rate(trends_api_errors_total[5m])",
            "legendFormat": "Errors/sec"
          }
        ]
      }
    ]
  }
}
```

---

## 🎯 Заключение

Эти интеграционные гайды покрывают основные способы интеграции с API Персонального Тренд-Анализатора. Для каждой платформы предоставлены:

- **Готовые к использованию примеры кода**
- **Обработка ошибок и таймаутов**
- **Мониторинг и логирование**
- **Лучшие практики безопасности**

### Рекомендации по производству:

1. **Используйте HTTPS** в production
2. **Настройте мониторинг** для отслеживания производительности
3. **Реализуйте retry логику** для обработки временных ошибок
4. **Кэшируйте результаты** на стороне клиента при необходимости
5. **Ограничивайте rate limit** для предотвращения перегрузки

### Поддержка:

Для получения дополнительной помощи по интеграции:
- Проверьте [OpenAPI документацию](./openapi.yaml)
- Используйте [Postman коллекцию](./postman_collection.json) для тестирования
- Обратитесь к [примерам cURL](./curl_examples.md)
