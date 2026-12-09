const { test, expect } = require('@playwright/test');

test.describe('UI Initialization Suite', () => {

  test.beforeEach(async ({ page }) => {
    // Navigate to the local Flask server before each test
    await page.goto('http://127.0.0.1:5000');
  });

  test('should load the application correctly', async ({ page }) => {
    await expect(page).toHaveTitle(/AI Chatbot/);
    await expect(page.locator('h1')).toBeVisible();
  });

  test('should create a new chat when the + button is clicked', async ({ page }) => {
    // Wait for the agent list to load
    await page.waitForSelector('.agent-group');

    // Count existing chats
    const initialChats = await page.locator('.chat-item').count();
    
    // Click the add chat button for the active agent
    await page.click('button[title="Create new chat"]');
    
    // Verify a new chat was added
    const newChats = await page.locator('.chat-item').count();
    expect(newChats).toBe(initialChats + 1);
    
    // Verify the new chat is active
    await expect(page.locator('.chat-item.active')).toHaveText(`Chat ${newChats}`);
  });
});

test.describe('Chat Interaction Suite', () => {

  test.beforeEach(async ({ page }) => {
    // Navigate to the local Flask server before each test
    await page.goto('http://127.0.0.1:5000');
  });

  test('should send a message and display the response', async ({ page }) => {
    // Intercept the API call to mock the backend response (prevents hitting real Groq API during tests)
    await page.route('**/chat', async route => {
      const json = { reply: 'This is an automated test response from the AI.' };
      await route.fulfill({ json });
    });

    const testMessage = 'Hello, can you help me create a syllabus?';

    // Type the message and submit
    await page.fill('#userInput', testMessage);
    await page.click('#sendButton');

    // Verify the user's message appears in the chat log
    const userMessage = page.locator('.message.user').last();
    await expect(userMessage).toHaveText(testMessage);

    // Verify the bot's mocked response appears
    const botMessage = page.locator('.message.bot').last();
    await expect(botMessage).toHaveText('This is an automated test response from the AI.');
  });

  test('should switch models and send the correct model in the payload', async ({ page }) => {
    let requestPayload = null;
    
    // Intercept the API call to capture the payload
    await page.route('**/chat', async route => {
      requestPayload = route.request().postDataJSON();
      await route.fulfill({ json: { reply: 'Model switched successfully.' } });
    });

    // Select the Qwen model from the dropdown
    await page.selectOption('#modelSelect', 'qwen/qwen3.8-27b');

    // Send a message
    await page.fill('#userInput', 'Testing model switch');
    await page.click('#sendButton');

    // Wait for the response to appear
    await expect(page.locator('.message.bot').last()).toHaveText('Model switched successfully.');

    // Verify the payload contained the correct model
    expect(requestPayload.model).toBe('qwen/qwen3.8-27b');
  });
});
