
 // script.js
 // Frontend logic for Senior Design chatbot

 // =========================================
 // AGENT AND CHAT DATA
 // =========================================

 // store agents retrieved from the backend
 const agents = [];


 // Track the currently selected agent and chat
 let activeAgentId = null;
 let activeChatId = null;

 // Unique ID for each new chat
 let nextChatId = 1;

 //Trzck the agent currentlty being edited
 let editingAgentId = null;

 // =========================================
 // HTML ELEMENTS
 // =========================================

 const chatLog = document.getElementById("chatLog");
 const chatForm = document.getElementById("chatForm");
 const userInput = document.getElementById("userInput");
 const sendButton = document.getElementById("sendButton");
 const modelSelect = document.getElementById("modelSelect");

 const agentList = document.getElementById("agentList");

 //agent creation elements
 const createAgentButton = document.getElementById("createAgentButton");
 const createAgentModal = document.getElementById("createAgentModal");
 const createAgentForm = document.getElementById("createAgentForm");
 const closeAgentModal = document.getElementById("closeAgentModal");
 const cancelAgentButton = document.getElementById("cancelAgentButton");

 const agentName = document.getElementById("agentName");
 const agentDescription = document.getElementById("agentDescription");
 const agentSystemPrompt = document.getElementById("agentSystemPrompt");
 const agentModel = document.getElementById("agentModel");



 // =========================================
 // FIND ACTIVE AGENT AND CHAT
 // =========================================

 function getActiveAgent() {
   return agents.find(
     agent => agent.id === activeAgentId
   );
 }

 function getActiveChat() {
   const agent = getActiveAgent();

   return agent?.chats.find(
     chat => chat.id === activeChatId
   );
 }


 // =========================================
 // CREATE MESSAGE ELEMENT
 // =========================================

 function createMessageElement(text, role) {
   const div = document.createElement("div");

   div.className = `message ${role}`;

   // Display text safely without interpreting HTML
   div.textContent = text;
   div.style.whiteSpace = "pre-wrap";

   return div;
 }


 // =========================================
 // DISPLAY CURRENT CHAT
 // =========================================

 function renderChat() {

   // Clear currently displayed messages
   chatLog.innerHTML = "";

   const chat = getActiveChat();

   if (!chat){
    userInput.disabled = true;
    sendButton.disabled = true;
    return;
   } 
    

   // Display conversation messages
   chat.messages.forEach(message => {

     // System instructions are not displayed
     if (message.role === "system") return;

     const displayRole =
       message.role === "assistant" ? "bot" : "user";

     const element = createMessageElement(
       message.content,
       displayRole
     );

     chatLog.appendChild(element);
   });

   // Display loading indicator
   if (chat.isLoading) {
     const loadingMessage = createMessageElement(
       "Thinking...",
       "bot"
     );

     chatLog.appendChild(loadingMessage);
   }

   // Scroll to the newest message
   chatLog.scrollTop = chatLog.scrollHeight;

   // Disable input while this chat is loading
   userInput.disabled = chat.isLoading;
   sendButton.disabled = chat.isLoading;
 }


 // =========================================
 // DISPLAY CHAT LIST
 // =========================================

 function renderChatList() {

  // Clear existing agent groups
  agentList.innerHTML = "";

  agents.forEach(agent => {

    // Create agent container
    const agentGroup = document.createElement("div");
    agentGroup.className = "agent-group";
    agentGroup.dataset.agentId = agent.id;

    // Create agent header
    const agentHeader = document.createElement("div");
    agentHeader.className = "agent-header";

    // Display agent name
    const agentTitle = document.createElement("h3");
    agentTitle.className = "agent-title";
    agentTitle.textContent = agent.name;
    agentTitle.title = agent.description || agent.name;

    // Create new chat button
    const addChatButton = document.createElement("button");

    addChatButton.type = "button";
    addChatButton.className = "add-chat-button";
    addChatButton.textContent = "+";
    addChatButton.title = "Create new chat";

    addChatButton.setAttribute(
      "aria-label",
      `Create new chat for ${agent.name}`
    );

    addChatButton.addEventListener("click", () => {
      createNewChat(agent.id);
    });

    agentHeader.appendChild(agentTitle);


// Create edit button for every agent
const editAgentButton = document.createElement("button");

editAgentButton.type = "button";
editAgentButton.className = "add-chat-button";
editAgentButton.textContent = "✎";
editAgentButton.title = "Edit agent";
editAgentButton.setAttribute(
  "aria-label",
  `Edit ${agent.name}`
);

editAgentButton.addEventListener("click", () => {
  editAgent(agent.id);
});

agentHeader.appendChild(editAgentButton);
agentHeader.appendChild(addChatButton);

    // Create container for agent chats
    const agentChats = document.createElement("div");
    agentChats.className = "agent-chats";

    // Display each chat belonging to this agent
    agent.chats.forEach(chat => {
      const chatRow = document.createElement("div");
      chatRow.className = "chat-row";
      const button = document.createElement("button");

      button.type = "button";
      button.className = "chat-item";
      button.textContent = chat.name;
      button.dataset.chatId = chat.id;

      // Highlight selected agent and chat
      if (
        agent.id === activeAgentId &&
        chat.id === activeChatId
      ) {
        button.classList.add("active");
      }

      button.addEventListener("click", () => {
        selectChat(agent.id, chat.id);
      });

      // Create delete chat button
      const deleteChatButton = document.createElement("button");

      deleteChatButton.type = "button";
      deleteChatButton.className = "delete-chat-button";
      deleteChatButton.textContent = "x";
      deleteChatButton.title = "Delete chat";

      deleteChatButton.setAttribute(
        "aria-label",
        `Delete ${chat.name}`
      );
      deleteChatButton.addEventListener("click", () => {
        deleteChat(agent.id, chat.id);
      });
      //add the buttons
      chatRow.appendChild(button);
      chatRow.appendChild(deleteChatButton);
      //add complete row to the agent
      agentChats.appendChild(chatRow);
    });

    agentGroup.appendChild(agentHeader);
    agentGroup.appendChild(agentChats);

    agentList.appendChild(agentGroup);
  });
}


 // =========================================
 // SELECT AN EXISTING CHAT
 // =========================================

 function selectChat(agentId, chatId) {
   const agent = agents.find(agent => agent.id === agentId);
   const selectedChat = agent?.chats.find(chat => chat.id === chatId);
   if (!selectedChat) return;
   activeAgentId = agentId;
   activeChatId = chatId;
   modelSelect.value = agent.model;
   document.querySelector(".chat-header h1").textContent = agent.name;
   renderChatList();
   renderChat();  
 }


 // =========================================
 // CREATE A NEW CHAT
 // =========================================

 function createNewChat(agentId = activeAgentId) {

   const agent = agents.find(agent => agent.id === agentId);

   if (!agent) return;

   // Create a new conversation
   const newChat = {
     id: nextChatId++,
     name: `Chat ${agent.chats.length + 1}`,
     messages: [
      {
         role: "system",
         content: agent.system_prompt
      }
    ],
     isLoading: false
   };

   // Add conversation to the agent
   agent.chats.push(newChat);
   console.log("New chat created: ", newChat);
   console.log("Agent chats: ", agent.chats);

   // Automatically switch to the new chat
   selectChat(agent.id, newChat.id);

   // Update the interface
   userInput.focus();
 }
// =========================================
// DELETE AN EXISTING CHAT
// =========================================
function deleteChat(agentId, chatId){
  const agent = agents.find(agent => agent.id === agentId);
  if (!agent) return;
  const chatIndex = agent.chats.findIndex(chat => chat.id === chatId);
  if (chatIndex === -1) return;
  const confirmed = confirm("Are you sure you want to delete this chat? " + "This action cannot be undone");

  if(!confirmed) return;
  agent.chats.splice(chatIndex, 1);
  if (activeAgentId === agentId && activeChatId === chatId){
    if (agent.chats.length > 0){
      selectChat(agent.id, agent.chats[0].id);
    } else {
      activeChatId = null;
      renderChatList();
      renderChat();
    } 
  } else {
    renderChatList();
  }
}




// =========================================
// EDIT AN EXISTING AGENT
// =========================================
function editAgent(agentId){
  const agent = agents.find(agent => agent.id === agentId);
  if(!agent) return;
  editingAgentId = agentId;

  //populate form with exisining configuration
  agentName.value = agent.name;
  agentDescription.value = agent.description;
  agentSystemPrompt.value = agent.system_prompt;
  agentModel.value = agent.model;

  //update modal title
  createAgentModal.querySelector("h2").textContent = "Edit Agent";
  createAgentForm.querySelector('button[type="submit"]').textContent = "Save Changes";
  createAgentModal.showModal();
}


 // =========================================
// CREATE AGENT MODAL
// =========================================

// Open agent creation form
createAgentButton.addEventListener("click", () => {
  editingAgentId = null;
  createAgentForm.reset();
  createAgentModal.querySelector("h2").textContent = "Create New Agent";
  createAgentForm.querySelector('button[type="submit"]').textContent = "Create Agent";
  createAgentModal.showModal();
});

// Close agent creation form
closeAgentModal.addEventListener("click", () => {
  createAgentModal.close();
});

// Cancel agent creation
cancelAgentButton.addEventListener("click", () => {
  createAgentModal.close();
});


// =========================================
// CREATE A NEW AGENT
// =========================================

createAgentForm.addEventListener("submit", async (event) => {

  event.preventDefault();

  // Collect agent configuration
  const agentData = {
    name: agentName.value.trim(),
    description: agentDescription.value.trim(),
    system_prompt: agentSystemPrompt.value.trim(),
    model: agentModel.value
  };

  // Validate required fields
  if (!agentData.name || !agentData.system_prompt) {
    alert("Agent name and system prompt are required.");
    return;
  }

  const saveButton = createAgentForm.querySelector(
    'button[type="submit"]'
  );

  saveButton.disabled = true;

  try {

    // Send agent configuration to Flask
    //determine whether to create or update an agent
    const isEditing = editingAgentId !== null;
    const targetAgentId = editingAgentId;
    const endpoint = isEditing ? `/agents/${targetAgentId}`: "/agents";
    const method = isEditing ? "PUT" : "POST";
    const response = await fetch(endpoint, {
      method: method,
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(agentData)
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.error || "Unable to create agent."
      );
    }

    if (isEditing) {

  // Find existing agent
  const agent = agents.find(
    agent => agent.id === targetAgentId
  );

  if (agent) {

    // Update agent configuration
    agent.name = data.name;
    agent.description = data.description;
    agent.system_prompt = data.system_prompt;
    agent.model = data.model;

    // Update system prompt in existing conversations
    agent.chats.forEach(chat => {

      chat.messages = chat.messages.filter(
        message => message.role !== "system"
      );

      chat.messages.unshift({
        role: "system",
        content: agent.system_prompt
      });
    });

    // Update header if editing the active agent
    if (agent.id === activeAgentId) {

      modelSelect.value = agent.model;

      document.querySelector(
        ".chat-header h1"
      ).textContent = agent.name;
    }

    renderChatList();
    renderChat();
  }

} else {

  // Create a new agent
  const newAgent = {
    ...data,
    chats: []
  };

  agents.push(newAgent);

  createNewChat(newAgent.id);
}

// Close and reset form
createAgentModal.close();
createAgentForm.reset();

editingAgentId = null;

  } catch (error) {

    console.error(error);
    alert(error.message);

  } finally {

    saveButton.disabled = false;
  }
});


// =========================================
// LOAD EXISTING AGENTS FROM BACKEND
// =========================================

async function loadAgents() {

  try {

    const response = await fetch("/agents");

    if (!response.ok) {
      throw new Error("Unable to retrieve agents.");
    }

    const savedAgents = await response.json();

    savedAgents.forEach(agent => {

      // Prevent duplicate agents
      if (agents.some(existing => existing.id === agent.id)) {
        return;
      }

      agents.push({
        ...agent,
        chats: [
          {
            id: nextChatId++,
            name: "Chat 1",
            messages: [
              {
                role: "system",
                content: agent.system_prompt
              }
            ],
            isLoading: false
          }
        ]
      });
    });

    if(agents.length > 0 && activeAgentId === null){
      const firstAgent = agents[0];
      selectChat(firstAgent.id, firstAgent.chats[0].id)
    } else {
      renderChatList();
      renderChat();
    }

  } catch (error) {

    console.error(error);
    alert("Unable to load existing agents.");
  }
}

 // =========================================
 // SEND MESSAGES TO PYTHON BACKEND
 // =========================================

 async function fetchBotReply(messages, model) {

  

  const response = await fetch("/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    // Include the model in the payload sent to Python
    body: JSON.stringify({ messages: messages, model: model })
  });

   // Check for server errors
   if (!response.ok) {
     throw new Error(
       `Server error: ${response.status}`
     );
   }

   const data = await response.json();

   return data.reply;
 }


 // =========================================
 // HANDLE USER MESSAGES
 // =========================================

 chatForm.addEventListener("submit", async (event) => {

   event.preventDefault();

   // Get the currently selected chat
   const agent = getActiveAgent();
   const chat = getActiveChat();

   // Get the user's message
   const userMessage = userInput.value.trim();

   if (!agent || !chat || !userMessage || chat.isLoading) {
     return;
   }

   // Add user message to this chat's history
   chat.messages.push({
     role: "user",
     content: userMessage
   });

   // Mark chat as waiting for a response
   chat.isLoading = true;

   // Clear input
   userInput.value = "";

   // Display updated conversation
   renderChat();

   try {

     // Send this chat's messages to Groq
     const reply = await fetchBotReply(chat.messages, agent.model);

     // Save AI response to this conversation
     chat.messages.push({
       role: "assistant",
       content: reply
     });

   } catch (error) {

     console.error(error);

     // Remove the failed user message from API history
     chat.messages.pop();

     // Display an error message
     alert("Error: Unable to contact the chatbot")

   } finally {

     // Mark this chat as finished loading
     chat.isLoading = false;

     // Only update the visible chat if the user
     // is still viewing the same conversation
     if (getActiveChat() === chat) {
       renderChat();
       userInput.focus();
     }
   }
 });


 // =========================================
// MODEL SELECTION
// =========================================

modelSelect.addEventListener("change", () => {

  const agent = getActiveAgent();

  if (!agent) return;

  agent.model = modelSelect.value;
});


 // =========================================
 // INITIAL PAGE RENDER
 // =========================================

 renderChatList();
 renderChat();
 createAgentButton.disabled = true;
 loadAgents().finally(() =>{ createAgentButton.disabled = false;});
