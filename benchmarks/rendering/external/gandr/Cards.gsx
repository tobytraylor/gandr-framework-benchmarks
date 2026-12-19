// Canonical cards workload. Runtime strings stay in normal generated model state.
// Topology is fixed at the canonical four sections / eight cards per section.
fn Card(title: string, parity: string, feature0: string, feature1: string, feature2: string, feature3: string, feature4: string) {
    return (
        <article class="card" data-card-id={parity}>
            <div class="card-header"><img src="/images/benchmark.png" alt="Benchmark chart" class="card-image" /></div>
            <div class="card-body">
                <h3 class="card-title">{title}</h3>
                <p class="card-description">Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</p>
                <ul class="feature-list">
                    <li class="feature-item">{feature0}</li>
                    <li class="feature-item">{feature1}</li>
                    <li class="feature-item">{feature2}</li>
                    <li class="feature-item">{feature3}</li>
                    <li class="feature-item">{feature4}</li>
                </ul>
                <button class="btn-primary" type="button">View Details</button>
            </div>
        </article>
    );
}
fn Section(title: string, parity: string, title0: string, title1: string, title2: string, title3: string, feature0: string, feature1: string, feature2: string, feature3: string, feature4: string, even: string, odd: string) {
    return (
        <section class="card-section" data-section={parity}>
            <h2 class="section-title">{title}</h2>
            <div class="card-grid">
                <Card title={title0} parity={even} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title1} parity={odd} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title2} parity={even} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title3} parity={odd} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title0} parity={even} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title1} parity={odd} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title2} parity={even} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
                <Card title={title3} parity={odd} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} />
            </div>
        </section>
    );
}
fn App() {
    signal section0 = "Performance Metrics";
    signal section1 = "Rendering Speed";
    signal section2 = "Memory Efficiency";
    signal section3 = "Framework Comparison";
    signal title0 = "Latency Analysis";
    signal title1 = "Throughput Metrics";
    signal title2 = "Memory Usage";
    signal title3 = "CPU Utilization";
    signal feature0 = "Sub-millisecond response times";
    signal feature1 = "Zero-copy rendering pipeline";
    signal feature2 = "SIMD-accelerated escaping";
    signal feature3 = "Pre-allocated buffers";
    signal feature4 = "Minimal heap allocations";
    signal even = "even";
    signal odd = "odd";
    return <>
        <header class="hero-section">
            <h1 class="title">SSR Framework Benchmark</h1>
            <p class="subtitle">Comparing Proa, Leptos, Dioxus, and Yew</p>
        </header>
        <main class="main-content">
            <Section title={section0} parity={even} title0={title0} title1={title1} title2={title2} title3={title3} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} even={even} odd={odd} />
            <Section title={section1} parity={odd} title0={title0} title1={title1} title2={title2} title3={title3} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} even={even} odd={odd} />
            <Section title={section2} parity={even} title0={title0} title1={title1} title2={title2} title3={title3} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} even={even} odd={odd} />
            <Section title={section3} parity={odd} title0={title0} title1={title1} title2={title2} title3={title3} feature0={feature0} feature1={feature1} feature2={feature2} feature3={feature3} feature4={feature4} even={even} odd={odd} />
        </main>
        <footer class="footer"><p>Rendered by the SSR benchmark fixture</p></footer>
    </>;
}
