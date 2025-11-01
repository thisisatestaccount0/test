<template>
  <main>
    <!-- Hero Section -->
    <section id="home" class="hero">
      <div class="particles" ref="particlesContainer"></div>
      <div class="container hero-content">
        <div class="hero-text fade-in">
          <h1 class="typing-text">{{ displayText }}</h1>
          <p>探索数字化未来，创造无限可能</p>
          <div class="hero-buttons">
            <a href="#services" class="btn">探索服务</a>
            <a href="#contact" class="btn btn-secondary">联系我们</a>
          </div>
        </div>
        <div class="hero-visual fade-in">
          <div class="geometric-shapes">
            <div class="shape shape-1"></div>
            <div class="shape shape-2"></div>
            <div class="shape shape-3"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- Services Section -->
    <section id="services" class="services">
      <div class="container">
        <h2 class="fade-in">核心服务</h2>
        <div class="services-grid">
          <div class="service-card fade-in" v-for="service in services" :key="service.id">
            <div class="service-icon">
              <component :is="service.icon" />
            </div>
            <h3>{{ service.title }}</h3>
            <p>{{ service.description }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Projects Section -->
    <section id="projects" class="projects">
      <div class="container">
        <h2 class="fade-in">精选项目</h2>
        <div class="projects-grid">
          <div
            class="project-card fade-in"
            v-for="project in projects"
            :key="project.id"
            @click="openProjectModal(project)"
          >
            <div class="project-image">
              <img :src="project.image" :alt="project.title" />
              <div class="project-overlay">
                <h3>{{ project.title }}</h3>
                <p>{{ project.shortDescription }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- About Section -->
    <section id="about" class="about">
      <div class="container">
        <h2 class="fade-in">关于我们</h2>
        <div class="about-content">
          <div class="about-text fade-in">
            <h3>引领数字化转型新时代</h3>
            <p>
              数字创新实验室致力于为企业提供前沿的数字化解决方案，通过创新技术推动业务增长和效率提升。
            </p>
            <p>
              我们的团队由经验丰富的技术专家组成，在人工智能、云计算、大数据等领域拥有深厚的技术积累。
            </p>
          </div>
          <div class="stats fade-in">
            <div class="stat-item" v-for="stat in stats" :key="stat.label">
              <div class="stat-number" :data-target="stat.value">{{ 0 }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Contact Section -->
    <section id="contact" class="contact">
      <div class="container">
        <h2 class="fade-in">联系我们</h2>
        <div class="contact-content">
          <div class="contact-info fade-in">
            <h3>开启合作之旅</h3>
            <p>让我们一起探索数字化转型的无限可能，为您的企业创造更大价值。</p>
            <div class="contact-details">
              <div class="contact-item"><strong>邮箱:</strong> contact@digitallab.com</div>
              <div class="contact-item"><strong>电话:</strong> +86 123 4567 8900</div>
              <div class="contact-item"><strong>地址:</strong> 北京市朝阳区科技园A座</div>
            </div>
          </div>
          <form class="contact-form fade-in" @submit.prevent="submitForm">
            <div class="form-group">
              <input type="text" v-model="form.name" placeholder="姓名" required />
            </div>
            <div class="form-group">
              <input type="email" v-model="form.email" placeholder="邮箱" required />
            </div>
            <div class="form-group">
              <textarea v-model="form.message" placeholder="消息内容" rows="5" required></textarea>
            </div>
            <button type="submit" class="btn">发送消息</button>
          </form>
        </div>
      </div>
    </section>

    <!-- Project Modal -->
    <div class="modal" v-if="selectedProject" @click="closeProjectModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>{{ selectedProject.title }}</h3>
          <button class="modal-close" @click="closeProjectModal">&times;</button>
        </div>
        <div class="modal-body">
          <img :src="selectedProject.image" :alt="selectedProject.title" />
          <p>{{ selectedProject.fullDescription }}</p>
        </div>
      </div>
    </div>

    <!-- Success Message -->
    <div class="success-message" v-if="showSuccess" @click="showSuccess = false">
      <div class="success-content">
        <h3>✨ 消息发送成功！</h3>
        <p>我们会尽快与您联系。</p>
      </div>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'

// Typing effect
const displayText = ref('')
const fullText = '数字创新实验室'
let charIndex = 0

// Form data
const form = ref({
  name: '',
  email: '',
  message: '',
})

// Modal state
const selectedProject = ref<{
  id: number
  title: string
  shortDescription: string
  fullDescription: string
  image: string
} | null>(null)
const showSuccess = ref(false)

// Services data
const services = ref([
  {
    id: 1,
    title: '人工智能解决方案',
    description: '提供智能化的AI解决方案，助力企业实现自动化和智能化转型',
    icon: 'AIIcon',
  },
  {
    id: 2,
    title: '云计算服务',
    description: '安全可靠的云计算基础设施，支持企业快速扩展和部署',
    icon: 'CloudIcon',
  },
  {
    id: 3,
    title: '大数据分析',
    description: '深度挖掘数据价值，为企业决策提供精准的数据支持',
    icon: 'DataIcon',
  },
  {
    id: 4,
    title: '区块链技术',
    description: '构建去中心化的信任体系，保障数据安全和透明',
    icon: 'BlockchainIcon',
  },
])

// Projects data
const projects = ref([
  {
    id: 1,
    title: '智能客服系统',
    shortDescription: '基于NLP的智能客服解决方案',
    fullDescription:
      '采用最新的自然语言处理技术，为企业提供24/7智能客服服务，大幅提升客户满意度和服务效率。',
    image: 'https://picsum.photos/seed/project1/400/300.jpg',
  },
  {
    id: 2,
    title: '数据可视化平台',
    shortDescription: '实时数据分析与可视化展示',
    fullDescription: '强大的数据可视化平台，支持多维度数据分析，帮助企业快速洞察业务趋势和机会。',
    image: 'https://picsum.photos/seed/project2/400/300.jpg',
  },
  {
    id: 3,
    title: '供应链管理系统',
    shortDescription: '智能化供应链优化方案',
    fullDescription: '整合物联网和AI技术，实现供应链全流程智能化管理，降低运营成本，提升效率。',
    image: 'https://picsum.photos/seed/project3/400/300.jpg',
  },
  {
    id: 4,
    title: '金融风控平台',
    shortDescription: 'AI驱动的风险控制系统',
    fullDescription: '基于机器学习的金融风控解决方案，实时识别和预警潜在风险，保障金融安全。',
    image: 'https://picsum.photos/seed/project4/400/300.jpg',
  },
  {
    id: 5,
    title: '智慧城市解决方案',
    shortDescription: '城市数字化转型综合方案',
    fullDescription:
      '整合多种智能技术，为城市管理部门提供全方位的数字化解决方案，提升城市管理效率。',
    image: 'https://picsum.photos/seed/project5/400/300.jpg',
  },
  {
    id: 6,
    title: '医疗影像分析系统',
    shortDescription: 'AI辅助医疗诊断平台',
    fullDescription: '运用深度学习技术辅助医生进行医学影像分析，提高诊断准确性和效率。',
    image: 'https://picsum.photos/seed/project6/400/300.jpg',
  },
])

// Stats data
const stats = ref([
  { label: '服务客户', value: 500 },
  { label: '完成项目', value: 1200 },
  { label: '技术专家', value: 50 },
  { label: '获得奖项', value: 30 },
])

// Typing effect
const typeWriter = () => {
  if (charIndex < fullText.length) {
    displayText.value += fullText.charAt(charIndex)
    charIndex++
    setTimeout(typeWriter, 100)
  }
}

// Form submission
const submitForm = () => {
  showSuccess.value = true
  form.value = { name: '', email: '', message: '' }
  setTimeout(() => {
    showSuccess.value = false
  }, 3000)
}

// Modal functions
const openProjectModal = (project: {
  id: number
  title: string
  shortDescription: string
  fullDescription: string
  image: string
}) => {
  selectedProject.value = project
}

const closeProjectModal = () => {
  selectedProject.value = null
}

// Number animation
const animateNumbers = () => {
  const statNumbers = document.querySelectorAll('.stat-number')
  statNumbers.forEach((stat) => {
    const target = parseInt(stat.getAttribute('data-target')!)
    let current = 0
    const increment = target / 100
    const timer = setInterval(() => {
      current += increment
      if (current >= target) {
        stat.textContent = target + '+'
        clearInterval(timer)
      } else {
        stat.textContent = Math.floor(current) + '+'
      }
    }, 20)
  })
}

// Scroll animations
const observeElements = () => {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible')

          // Trigger number animation when stats section is visible
          if (entry.target.classList.contains('stats')) {
            animateNumbers()
          }
        }
      })
    },
    { threshold: 0.1 }
  )

  document.querySelectorAll('.fade-in').forEach((el) => {
    observer.observe(el)
  })
}

// Particles animation
const createParticles = () => {
  const container = document.querySelector('.particles')
  if (!container) return

  for (let i = 0; i < 50; i++) {
    const particle = document.createElement('div')
    particle.className = 'particle'
    particle.style.width = Math.random() * 4 + 'px'
    particle.style.height = particle.style.width
    particle.style.left = Math.random() * 100 + '%'
    particle.style.top = Math.random() * 100 + '%'
    particle.style.animationDelay = Math.random() * 20 + 's'
    particle.style.animationDuration = Math.random() * 20 + 20 + 's'
    container.appendChild(particle)
  }
}

onMounted(() => {
  typeWriter()
  nextTick(() => {
    observeElements()
    createParticles()
  })
})
</script>

<style scoped>
/* Hero Section */
.hero {
  height: 100vh;
  position: relative;
  display: flex;
  align-items: center;
  overflow: hidden;
}

.particles {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.particle {
  position: absolute;
  background: var(--primary-color);
  border-radius: 50%;
  opacity: 0.3;
  animation: float linear infinite;
}

@keyframes float {
  0% {
    transform: translateY(100vh) rotate(0deg);
    opacity: 0;
  }
  10% {
    opacity: 0.3;
  }
  90% {
    opacity: 0.3;
  }
  100% {
    transform: translateY(-100vh) rotate(720deg);
    opacity: 0;
  }
}

.hero-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
  align-items: center;
  z-index: 1;
  position: relative;
}

.hero-text h1 {
  font-size: clamp(3rem, 6vw, 5rem);
  margin-bottom: 1rem;
  line-height: 1.2;
}

.hero-text p {
  font-size: 1.25rem;
  margin-bottom: 2rem;
  color: var(--text-secondary);
}

.hero-buttons {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.btn-secondary {
  background: transparent;
  border: 2px solid var(--primary-color);
  color: var(--primary-color);
}

.btn-secondary:hover {
  background: var(--primary-color);
  color: var(--bg-dark);
}

.hero-visual {
  position: relative;
  height: 400px;
}

.geometric-shapes {
  position: relative;
  width: 100%;
  height: 100%;
}

.shape {
  position: absolute;
  border: 2px solid var(--primary-color);
  border-radius: 50%;
  opacity: 0.3;
}

.shape-1 {
  width: 200px;
  height: 200px;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation: rotate 20s linear infinite;
}

.shape-2 {
  width: 150px;
  height: 150px;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation: rotate 15s linear infinite reverse;
  border-color: var(--accent-color);
}

.shape-3 {
  width: 100px;
  height: 100px;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation: rotate 10s linear infinite;
  border-color: var(--secondary-color);
}

@keyframes rotate {
  0% {
    transform: translate(-50%, -50%) rotate(0deg);
  }
  100% {
    transform: translate(-50%, -50%) rotate(360deg);
  }
}

/* Services Section */
.services {
  background: rgba(26, 26, 46, 0.5);
}

.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
}

.service-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(0, 212, 255, 0.2);
  border-radius: 15px;
  padding: 2rem;
  text-align: center;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.service-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, var(--primary-color), var(--accent-color));
  transform: scaleX(0);
  transition: transform 0.3s ease;
}

.service-card:hover {
  transform: translateY(-10px);
  box-shadow: 0 20px 40px rgba(0, 212, 255, 0.2);
  border-color: var(--primary-color);
}

.service-card:hover::before {
  transform: scaleX(1);
}

.service-icon {
  width: 60px;
  height: 60px;
  margin: 0 auto 1.5rem;
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.5rem;
}

/* Projects Section */
.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 2rem;
}

.project-card {
  cursor: pointer;
  border-radius: 15px;
  overflow: hidden;
  transition: transform 0.3s ease;
}

.project-card:hover {
  transform: scale(1.05);
}

.project-image {
  position: relative;
  height: 250px;
  overflow: hidden;
}

.project-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.project-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(to bottom, transparent, rgba(0, 0, 0, 0.8));
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding: 2rem;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.project-card:hover .project-overlay {
  opacity: 1;
}

.project-card:hover .project-image img {
  transform: scale(1.1);
}

/* About Section */
.about {
  background: rgba(26, 26, 46, 0.5);
}

.about-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
  align-items: center;
}

.stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 2rem;
}

.stat-item {
  text-align: center;
  padding: 2rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  border: 1px solid rgba(0, 212, 255, 0.2);
}

.stat-number {
  font-size: 2.5rem;
  font-weight: 700;
  color: var(--primary-color);
  margin-bottom: 0.5rem;
}

.stat-label {
  color: var(--text-secondary);
}

/* Contact Section */
.contact-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
}

.contact-info h3 {
  color: var(--primary-color);
  margin-bottom: 1rem;
}

.contact-details {
  margin-top: 2rem;
}

.contact-item {
  margin-bottom: 1rem;
  color: var(--text-secondary);
}

.contact-form {
  background: rgba(255, 255, 255, 0.05);
  padding: 2rem;
  border-radius: 15px;
  border: 1px solid rgba(0, 212, 255, 0.2);
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.3);
  border-radius: 8px;
  color: white;
  font-family: inherit;
  transition: all 0.3s ease;
}

.form-group input::placeholder,
.form-group textarea::placeholder {
  color: var(--text-secondary);
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--primary-color);
  background: rgba(255, 255, 255, 0.15);
}

/* Modal */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 2rem;
}

.modal-content {
  background: var(--bg-medium);
  border-radius: 15px;
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  border: 1px solid rgba(0, 212, 255, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 2rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-close {
  background: none;
  border: none;
  color: white;
  font-size: 2rem;
  cursor: pointer;
}

.modal-body {
  padding: 2rem;
}

.modal-body img {
  width: 100%;
  height: 300px;
  object-fit: cover;
  border-radius: 8px;
  margin-bottom: 1rem;
}

/* Success Message */
.success-message {
  position: fixed;
  top: 100px;
  right: 20px;
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  padding: 1.5rem;
  border-radius: 10px;
  box-shadow: 0 10px 30px rgba(0, 212, 255, 0.3);
  z-index: 3000;
  cursor: pointer;
  animation: slideIn 0.3s ease;
}

@keyframes slideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-content {
    grid-template-columns: 1fr;
    gap: 2rem;
    text-align: center;
  }

  .hero-visual {
    height: 300px;
  }

  .about-content,
  .contact-content {
    grid-template-columns: 1fr;
    gap: 2rem;
  }

  .stats {
    grid-template-columns: 1fr;
  }

  .projects-grid {
    grid-template-columns: 1fr;
  }

  .services-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .hero-buttons {
    flex-direction: column;
    align-items: center;
  }

  .btn {
    width: 200px;
  }
}
</style>
