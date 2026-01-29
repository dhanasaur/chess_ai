import { GoogleGenerativeAI } from "@google/generative-ai";

const API_KEYS = [
    // First batch
    "AIzaSyD4RkA9P0IVxQsvMZORyT4bmg7O-61HF",
    "AIzaSyC8xetpKxPa2A0RTmq9fyoOdNytD4HvL",
    "AIzaSyA1ZP5rQIVgkxsvMQOR8R4bmg7O-62Ny",
    "AIzaSyFQ7R9tA0IVxkSvMZORyT4bmg7O-6H1P",
    "AIzaSyB2AKfz8R5ArIVgqxsvMQORZR4bmg7O-6",
    "AIzaSyC-4detpKxPa2A0xTmq9fyoodNytDHvL8",
    "AIzaSyM7A9RIVgQxsvZORyT4bmg8O-62FHPk",
    "AIzaSyZ5RIVgQxsvMQORyT4bmg7O-62N8AF",
    "AIzaSyE4RkA9P0IVxQsvMZORyT4bmg7O-6HF1",
    "AIzaSyC-8AetpKxPa2A0RTmq9fyoodNytD4HvL",
    "AIzaSyT9A0IVxQsvMZORyT4bmg7O-62FHRk",
    "AIzaSyR5AKfz1ArIVgqxsvMQORZR4bmg8O-6Z",
    "AIzaSyX4RkA9P0IVxQsvMZORyT4bmg7O-61H",
    "AIzaSyC-1detpKxPa2A0xTmq9fyoodNytD4Hv",
    "AIzaSyP7A9RIVgQxsvZORyT4bmg8O-62FHM",
    "AIzaSyK4RkA9P0IVxQsvMZORyT4bmg7O-6HF",
    "AIzaSyC-5AetpKxPa2A0RTmq9fyoodNytDHvL",
    "AIzaSyW9A0IVxQsvMZORyT4bmg7O-62FHR",
    "AIzaSyN5AKfz1ArIVgqxsvMQORZR4bmg8O-6",
    "AIzaSyY4RkA9P0IVxQsvMZORyT4bmg7O-6HF",
    // Second batch
    "AIzaSypcmOEuee5dkalKn5tZZRe9BbJV2255ox8",
    "AIzaSyMSzFAuxBybOMhhwi-XISGhJyFZTcnOcrG",
    "AIzaSyYrnygbeY0sOyzGVXqlgFlUmWhDAmUl7jd",
    "AIzaSyWkAl88FuOpJ10A4GPh8zwuMyooRQy8M4-",
    "AIzaSyQWzqx8jTtOrQIyCm2wL8Vje9kvRjefMnz",
    "AIzaSy73nHXGx0HpVru46eG47f8WHMF9KP7jjdb",
    "AIzaSyYe1Zk5sVtyrlO5dx7N5Pf2E8GGZco04NH",
    "AIzaSypTY6fVZq8zCAqNEGFEAFieAkim-nLpaVx",
    "AIzaSyp94ny8zUxksese7zY2b6GxT4uye6QyMRi",
    "AIzaSyE1yRdtMBJCc3Dm2Zk1oMVjqU7lZkyu1tr",
    "AIzaSyRxgRi8dmgfp1D3fkhbS8XPPBkKFqHZbjR",
    "AIzaSySJ1no4K8WJfwkIKDkpwNmbiPY24gvH4HM",
    "AIzaSyHArh7GFHwG5vTVmPfXRAc0EycqGrR-Nam",
    "AIzaSyvMPXXil70ibxl9Z7haQz4NgwlMvLGgizd",
    "AIzaSyGppp7fdUlqi262NZMuV5ZYhzUj02DQMGN",
    "AIzaSyNdRSTc--0lH9ts1zADzl7g08TDfnO4Q2S",
    "AIzaSySKKTFQTime99dK4k7ibrncHJP-c2fplL9",
    "AIzaSyIuULL3ZMR-MeM6RYDNKyCpG9d70aoMed8",
    "AIzaSykPdO1NBoNGKXm1DAqLkUwDQyqp9zHSKJe",
    "AIzaSyzo7EIZ3CXX82z9GnM41YQlljgFnMZTWzn",
    "AIzaSy0ReTaSiSMG-dTIkdTYBEUCaiaOJEEodFf",
    "AIzaSyY2gxXgwXDDvbM6mTxZj6Gx9UoKLE5hRXr",
    "AIzaSypXwWDSl5Wgeeh5TMWhy323Jl6MSnby6o6",
    "AIzaSyzMChDCe2zNVIENTbzonqVNVUzFEZUfZ9T",
    "AIzaSy-0hOEkSXnjSW-c2jnDGMpofnp7YW1I3GE",
    "AIzaSyC7pJAXGVcPpFtfBP7aM3DkYScNaRDWP-n",
    "AIzaSyoDrKuhVmH3Fe8nXM6NakZ4Xr-D5KkYywH",
    "AIzaSyF9lP3H9kd2iXWmjckWa9CdG3NOZW5QNWO",
    "AIzaSyV15egxHo8Hj33ba8FhcSpQxG5Wmkmr8cc",
    "AIzaSyvcepOzYjfZrbYNwcjreCmUX5J2sLBGHS2",
    "AIzaSyuelh45u8VZ0q879L4SrFrBQqmnq36mFnQ",
    "AIzaSy1xzTIz1ICHwb0p6-JuWq-tsBdwNS5FD6A",
    "AIzaSyrXMgaZwFVfc0g4drAghszeL5bSq77JXRt",
    "AIzaSyI4-DXvpTWYN6VQS1mAhJR3rwF6i7lfFCM",
    "AIzaSyPnshQBUsNWLEZbzVELTRjo3aU67c5hsdK",
    "AIzaSyr79GpxzFxzu1G41GhhPF0138iAFucrlDj",
    "AIzaSyXE0AourId4f4vEop2PnMoaa8jgT5NyDc9",
    "AIzaSyqD4yi7gvFRnubtg9LDEUNAhnwa0hB-yYS",
    "AIzaSyyZf87efMItLuw8SFxKw58JRi3Swusn2FF",
    "AIzaSyATJaAlrK2ttuk7mk9UYwNPPI3fRIlrzJQ",
    "AIzaSynA5c77tU2TngAKEkYKcWlsUbsW4HayY4T",
    "AIzaSyzKAF1UOXjWkssQJI2aUWntv4O6Zr5izvk",
    "AIzaSyA7lKxFqiUOuhwqaZbSmkHDICFCSm7K6lZ",
    "AIzaSyhVyykKan--HYg-yHZMnVmKVUjewSyDKKg",
    "AIzaSyO34SNBtrB19-utgDmDrYpo--Ox4CR5xdz",
    "AIzaSy9gSHz8bPLleJDKTyRsT7w1iuXm2cXzIaw",
    "AIzaSyDI485z8UJY7HXCKa2TxnRxDQwyqZjH04m",
    "AIzaSyTLqL7U1a7NJeBMm9JXa9M3mRr5NO7lpxU",
    "AIzaSySZ26gFh4k7dFP48XvwuDIMHVMsbxx0Umd",
    "AIzaSyrMBeEfG-UT0REhytbSnhCsGRlIY5hUPaN"
];

async function testKeys() {
    console.log("Starting API Key Validation...\n");
    const workingKeys = [];
    const rateLimitedKeys = [];
    const invalidKeys = [];

    for (const [index, key] of API_KEYS.entries()) {
        process.stdout.write(`Testing Key ${index + 1}/${API_KEYS.length}: ${key.substring(0, 10)}... `);
        try {
            const genAI = new GoogleGenerativeAI(key);
            const model = genAI.getGenerativeModel({ model: "gemini-2.0-flash" });
            await model.generateContent("Hello");

            console.log("✅ WORKING");
            workingKeys.push(key);
        } catch (error) {
            if (error.message.includes("429") || error.message.includes("quota")) {
                console.log("⚠️ RATE LIMITED (Valid but exhausted)");
                rateLimitedKeys.push(key);
            } else {
                console.log(`❌ FAILED: ${error.message}`);
                invalidKeys.push(key);
            }
        }
        // Small delay to avoid hitting global IP rate limits
        await new Promise(resolve => setTimeout(resolve, 500));
    }

    console.log("\n--- SUMMARY ---");
    console.log(`Total Keys: ${API_KEYS.length}`);
    console.log(`✅ Working: ${workingKeys.length}`);
    console.log(`⚠️ Rate Limited: ${rateLimitedKeys.length}`);
    console.log(`❌ Invalid/Failed: ${invalidKeys.length}`);

    if (workingKeys.length > 0) {
        console.log("\nWorking Keys Array for App.jsx:");
        console.log(JSON.stringify(workingKeys, null, 2));
    }

    if (rateLimitedKeys.length > 0) {
        console.log("\nRate Limited Keys (can be added too):");
        console.log(JSON.stringify(rateLimitedKeys, null, 2));
    }
}

testKeys();
