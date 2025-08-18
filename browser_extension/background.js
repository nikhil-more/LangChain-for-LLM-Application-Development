function sendTabInfo(tabId, tab) {
  if (!tab.url || !tab.active) return;

  fetch("http://localhost:5000/receive_url", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      tabId: tabId,
      url: tab.url
    })
  })
  .then(response => response.json())
  .then(data => {
    if (data.close_tab === true) {
      chrome.tabs.remove(tabId);
    }
  })
  .catch(err => console.error("Error contacting server:", err));
}

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete') {
    sendTabInfo(tabId, tab);
  }
});

chrome.tabs.onActivated.addListener(activeInfo => {
  chrome.tabs.get(activeInfo.tabId, tab => {
    sendTabInfo(activeInfo.tabId, tab);
  });
});
