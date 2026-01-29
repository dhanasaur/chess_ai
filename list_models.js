
const key = "AIzaSyC-0detpKxPa2A0xTmq9fyoodNytD4HvLA";
const urlV1beta = `https://generativelanguage.googleapis.com/v1beta/models?key=${key}`;

console.log("Fetching v1beta models...");
try {
    const r1 = await fetch(urlV1beta);
    const d1 = await r1.json();
    if (r1.ok) {
        d1.models.forEach(m => {
            if (m.supportedGenerationMethods.includes('generateContent')) {
                console.log(m.name);
            }
        });
    } else {
        console.log("Error:", d1);
    }
} catch (e) {
    console.log("Failed:", e);
}
