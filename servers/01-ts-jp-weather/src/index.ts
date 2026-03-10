import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const WEATHER_API_BASE = "https://weather.tsukumijima.net/api/forecast";
const USER_AGENT = "WeatherMCPServer/1.0";

interface Temperature {
  celsius: string | null;
  fahrenheit: string | null;
}

interface ChanceOfRain {
  T00_06: string;
  T06_12: string;
  T12_18: string;
  T18_24: string;
}

interface ForecastDetail {
  weather: string | null;
  wind: string | null;
  wave: string | null;
}

interface ForecastDay {
  date: string;
  dateLabel: string;
  telop: string;
  detail: ForecastDetail;
  temperature: {
    min: Temperature;
    max: Temperature;
  };
  chanceOfRain: ChanceOfRain;
  image: {
    title: string;
    url: string;
  };
}

interface Location {
  area: string;
  prefecture: string;
  district: string;
  city: string;
}

interface Description {
  text: string;
  publicTime: string;
}

interface WeatherResponse {
  publicTime: string;
  publicTimeFormatted: string;
  publishingOffice: string;
  title: string;
  description: Description;
  forecasts: ForecastDay[];
  location: Location;
}

// Create server instance
const server = new McpServer({
  name: "weather",
  version: "1.0.0",
});

// Helper function for making API requests
async function makeWeatherRequest<T>(url: string): Promise<T | null> {
  const headers = {
    "User-Agent": USER_AGENT,
  };

  try {
    const response = await fetch(url, { headers });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return (await response.json()) as T;
  } catch (error) {
    console.error("Error making weather request:", error);
    return null;
  }
}

// Register weather tools
server.registerTool(
  "get_forecast",
  {
    description: "日本の地域の天気予報を取得します（Get weather forecast for a Japanese city）",
    inputSchema: {
      city: z
        .number()
        .describe(
          "地域ID (例: 130010=東京, 270000=大阪, 400010=福岡, 140010=横浜, 230010=名古屋, 010010=札幌, 340010=広島, 040010=仙台, 430010=熊本, 471010=那覇)",
        ),
    },
  },
  async ({ city }) => {
    const forecastUrl = `${WEATHER_API_BASE}?city=${city}`;
    const weatherData = await makeWeatherRequest<WeatherResponse>(forecastUrl);

    if (!weatherData) {
      return {
        content: [
          {
            type: "text",
            text: `天気予報の取得に失敗しました。都市ID ${city} が正しいか確認してください。`,
          },
        ],
      };
    }

    // Format the forecast
    const location = weatherData.location;
    const locationText = `${location.area} ${location.prefecture} ${location.district} ${location.city}`;

    let forecastText = `${weatherData.title}\n発表: ${weatherData.publishingOffice} (${weatherData.publicTimeFormatted})\n\n`;

    // Add description
    if (weatherData.description?.text) {
      forecastText += `【天気概況】\n${weatherData.description.text}\n\n`;
    }

    // Add forecasts for each day
    for (const forecast of weatherData.forecasts) {
      forecastText += `【${forecast.dateLabel} (${forecast.date})】\n`;
      forecastText += `天気: ${forecast.telop}\n`;

      if (forecast.detail.weather) {
        forecastText += `詳細: ${forecast.detail.weather}\n`;
      }

      if (forecast.detail.wind) {
        forecastText += `風: ${forecast.detail.wind}\n`;
      }

      if (forecast.detail.wave) {
        forecastText += `波: ${forecast.detail.wave}\n`;
      }

      // Temperature
      const minTemp = forecast.temperature.min.celsius;
      const maxTemp = forecast.temperature.max.celsius;
      if (minTemp || maxTemp) {
        forecastText += `気温: `;
        if (maxTemp) forecastText += `最高 ${maxTemp}°C `;
        if (minTemp) forecastText += `最低 ${minTemp}°C`;
        forecastText += `\n`;
      }

      // Chance of rain
      forecastText += `降水確率: `;
      forecastText += `0-6時:${forecast.chanceOfRain.T00_06} `;
      forecastText += `6-12時:${forecast.chanceOfRain.T06_12} `;
      forecastText += `12-18時:${forecast.chanceOfRain.T12_18} `;
      forecastText += `18-24時:${forecast.chanceOfRain.T18_24}\n`;
      forecastText += `\n`;
    }

    return {
      content: [
        {
          type: "text",
          text: forecastText,
        },
      ],
    };
  },
);


async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Weather MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Fatal error in main():", error);
  process.exit(1);
});