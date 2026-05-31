let bitdogIP = "";

const routinesKey = "beethoven_routines";
const historyKey = "beethoven_history";
const ipKey = "beethoven_bitdog_ip";

const defaultRoutines = [
  { name: "Pergunta do professor", color: "verde", touch: "curto", icon: "❓" },
  { name: "Mudança de assunto", color: "azul", touch: "medio", icon: "🔄" },
  { name: "Aviso importante", color: "amarelo", touch: "medio", icon: "💡" },
  { name: "Início de atividade", color: "roxo", touch: "curto", icon: "▶️" },
  { name: "Emergência", color: "vermelho", touch: "longo", icon: "🚨" },
  { name: "Hora do banho", color: "azul", touch: "curto", icon: "🛁" },
];

function getRoutines() {
  const saved = localStorage.getItem(routinesKey);
  return saved ? JSON.parse(saved) : defaultRoutines;
}

function saveRoutines(routines) {
  localStorage.setItem(routinesKey, JSON.stringify(routines));
}

function getHistory() {
  const saved = localStorage.getItem(historyKey);
  return saved ? JSON.parse(saved) : [];
}

function saveHistory(history) {
  localStorage.setItem(historyKey, JSON.stringify(history));
}

async function salvarIP() {
  const ip = document.getElementById("bitdogIP").value.trim();

  if (!ip) {
    alert("Digite o IP da BitDogLab.");
    return;
  }

  // Validar formato IP básico
  const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$/;
  if (!ipRegex.test(ip)) {
    alert("IP inválido. Use o formato: 192.168.1.150");
    return;
  }

  document.getElementById("status").textContent =
    "Status: Testando conexão com a placa...";

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 3000);

    const response = await fetch(`http://${ip}/confirmacao`, {
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (response.ok) {
      bitdogIP = ip;
      localStorage.setItem(ipKey, ip);
      document.getElementById("status").textContent =
        `Status: ✅ Conectado com a BitDogLab (${ip})`;
      alert("IP salvo com sucesso! Placa conectada.");
    } else {
      throw new Error("Placa não respondeu.");
    }
  } catch (error) {
    document.getElementById("status").textContent =
      `Status: ❌ Não consegui conectar com ${ip}`;
    alert(
      `Erro ao conectar com ${ip}.\n\nVerifique:\n- Se o IP está correto\n- Se a placa está ligada\n- Se estão na mesma rede Wi-Fi`,
    );
  }
}

async function sendRoutine(routine) {
  if (!bitdogIP) {
    alert("Informe e salve o IP da BitDogLab primeiro.");
    return;
  }

  const studentName = document.getElementById("studentName").value || "Aluno";

  const command = {
    aluno: studentName,
    rotina: routine.name,
    cor: routine.color,
    toque: routine.touch,
    icone: routine.icon,
    timestamp: new Date().toISOString(),
  };

  // Mostrar status de envio
  document.getElementById("confirmationStatus").textContent =
    "Conectando com a placa...";

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 5000); // Timeout de 5 segundos

    const response = await fetch(`http://${bitdogIP}/alerta`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(command),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      throw new Error("Erro ao enviar alerta.");
    }

    document.getElementById("confirmationStatus").textContent =
      "Alerta enviado. Aguardando confirmação do aluno...";

    addHistory(command);
  } catch (error) {
    console.error(error);
    let mensagemErro = "Não foi possível conectar com a BitDogLab.";

    if (error.name === "AbortError") {
      mensagemErro +=
        " (Timeout) Verifique se a placa está ligada e o IP está correto.";
    } else {
      mensagemErro += " Verifique o IP e o Wi-Fi.";
    }

    document.getElementById("confirmationStatus").textContent =
      "❌ Erro: " + mensagemErro;

    alert(mensagemErro);
  }
}

async function verificarConfirmacao() {
  if (!bitdogIP) return;

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 3000); // Timeout de 3 segundos

    const response = await fetch(`http://${bitdogIP}/confirmacao`, {
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      throw new Error("Erro ao verificar confirmação.");
    }

    const data = await response.json();

    if (data.confirmado) {
      document.getElementById("confirmationStatus").textContent =
        `✅ Aluno confirmou o alerta: ${data.rotina}`;

      const history = getHistory();

      const jaRegistrado = history.some((item) =>
        item.text.includes(`confirmou recebimento do alerta: ${data.rotina}`),
      );

      if (!jaRegistrado) {
        history.unshift({
          text: `✅ Aluno confirmou recebimento do alerta: ${data.rotina}`,
          date: new Date().toLocaleString("pt-BR"),
        });

        saveHistory(history.slice(0, 10));
        renderHistory();
      }
    } else {
      document.getElementById("confirmationStatus").textContent =
        "Aguardando confirmação do aluno...";
    }
  } catch (error) {
    // Apenas registra no console sem mostrar alerta
    if (error.name === "AbortError") {
      console.log("Timeout ao verificar confirmação - verifique a conexão.");
    } else {
      console.log("Erro ao verificar confirmação:", error.message);
    }
  }
}

function addHistory(command) {
  const history = getHistory();

  history.unshift({
    text: `${command.icone} ${command.rotina} enviada para ${command.aluno} - ${command.cor} / ${command.toque}`,
    date: new Date().toLocaleString("pt-BR"),
  });

  saveHistory(history.slice(0, 10));
  renderHistory();
}

function addRoutine() {
  const name = document.getElementById("routineName").value.trim();
  const color = document.getElementById("routineColor").value;
  const touch = document.getElementById("routineTouch").value;
  const icon = document.getElementById("routineIcon").value;

  if (!name) {
    alert("Digite o nome da rotina.");
    return;
  }

  const routines = getRoutines();

  routines.push({
    name,
    color,
    touch,
    icon,
  });

  saveRoutines(routines);

  document.getElementById("routineName").value = "";

  renderRoutines();
}

function deleteRoutine(index) {
  const routines = getRoutines();
  const deletedRoutine = routines[index];
  routines.splice(index, 1);
  saveRoutines(routines);
  renderRoutines();

  // Resetar a placa após deletar
  if (bitdogIP) {
    fetch(`http://${bitdogIP}/reset`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    }).catch((error) => {
      console.log(
        "Aviso: Não foi possível resetar a placa. Verifique a conexão.",
      );
    });
  }

  // Limpar o status de confirmação
  document.getElementById("confirmationStatus").textContent =
    `Rotina "${deletedRoutine.name}" removida. Aguardando...`;
}

function renderRoutines() {
  const routineList = document.getElementById("routineList");
  const routines = getRoutines();

  routineList.innerHTML = "";

  routines.forEach((routine, index) => {
    const card = document.createElement("div");

    card.className = `routine-card ${routine.color}`;

    card.innerHTML = `
      <div class="routine-icon">${routine.icon}</div>
      <h3>${routine.name}</h3>
      <p><strong>Cor:</strong> ${routine.color}</p>
      <p><strong>Toque:</strong> ${routine.touch}</p>

      <button onclick='sendRoutine(${JSON.stringify(routine)})'>
        Enviar alerta
      </button>

      <button class="delete-btn" onclick="deleteRoutine(${index})">
        Excluir
      </button>
    `;

    routineList.appendChild(card);
  });
}

function renderHistory() {
  const historyList = document.getElementById("historyList");
  const history = getHistory();

  historyList.innerHTML = "";

  history.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.date} - ${item.text}`;
    historyList.appendChild(li);
  });
}

function carregarDadosIniciais() {
  const savedIP = localStorage.getItem(ipKey);

  if (savedIP) {
    bitdogIP = savedIP;
    document.getElementById("bitdogIP").value = savedIP;
    document.getElementById("status").textContent =
      `Status: IP salvo (${savedIP})`;
  }

  renderRoutines();
  renderHistory();
}

document.getElementById("addRoutineBtn").addEventListener("click", addRoutine);

setInterval(() => {
  if (bitdogIP) {
    verificarConfirmacao();
  }
}, 5000);

carregarDadosIniciais();
