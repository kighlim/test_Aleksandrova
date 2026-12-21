// ============================================================================
// Лабораторная работа № 6. Интеграционное тестирование: нисходящее
// тестирование с модулями-заглушками.
// Вариант 1: в одномерном массиве из n вещественных элементов:
//   1) сумму отрицательных элементов;
//   2) произведение элементов, расположенных между максимальным и
//      минимальным элементами (если между ними нет элементов, произведение = 1);
//   3) упорядочить элементы массива по возрастанию.
//
// Модули программы:
//   main (верхний управляющий модуль) -> sumNegative (M1),
//   productBetweenMinMax (M2), sortAscending (M3).
// Заглушки: stubSumNegative, stubProduct, stubSort (возвращают маркеры:
//   -111.0, -222.0 и оставляют массив без изменений).
//
// Запуск:
//   lab6               — автоматический прогон: этапы нисходящего тестирования
//                        (этапы 1–4) + тесты реальных модулей
//   lab6 --interactive — ввод массива с клавиатуры (все модули реальные)
// ============================================================================
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

#ifdef _WIN32
#define NOMINMAX          // отключаем макросы min/max из windows.h
#include <windows.h>
#endif

const double STUB_SUM = -111.0;
const double STUB_PRODUCT = -222.0;

// ------------------------- Реальные модули -------------------------
// M1: сумма отрицательных элементов
double sumNegative(const std::vector<double>& a) {
    double s = 0.0;
    for (double v : a) {
        if (v < 0) s += v;
    }
    return s;
}

// M2: произведение элементов между максимальным и минимальным элементами
double productBetweenMinMax(const std::vector<double>& a) {
    if (a.empty()) return 1.0;
    size_t iMin = 0, iMax = 0;
    for (size_t i = 1; i < a.size(); ++i) {
        if (a[i] < a[iMin]) iMin = i;   // первое вхождение минимума
        if (a[i] > a[iMax]) iMax = i;   // первое вхождение максимума
    }
    size_t l = std::min(iMin, iMax);
    size_t r = std::max(iMin, iMax);
    if (r - l <= 1) return 1.0;         // элементов между нет — пустое произведение
    double p = 1.0;
    for (size_t i = l + 1; i < r; ++i) p *= a[i];
    return p;
}

// M3: сортировка по возрастанию
void sortAscending(std::vector<double>& a) {
    std::sort(a.begin(), a.end());
}

// ------------------------- Модули-заглушки -------------------------
double stubSumNegative(const std::vector<double>&) { return STUB_SUM; }
double stubProduct(const std::vector<double>&) { return STUB_PRODUCT; }
void stubSort(std::vector<double>&) { /* ничего не делает: массив не меняется */ }

// ------------------------- Верхний модуль -------------------------
struct PipelineResult {
    double sum;
    double product;
    std::vector<double> sortedArray;
};

// useReal1/2/3: true — реальный модуль, false — заглушка
PipelineResult runPipeline(const std::vector<double>& input,
                           bool useReal1 = true, bool useReal2 = true, bool useReal3 = true) {
    PipelineResult res;
    res.sum = useReal1 ? sumNegative(input) : stubSumNegative(input);
    res.product = useReal2 ? productBetweenMinMax(input) : stubProduct(input);
    res.sortedArray = input;
    if (useReal3) {
        sortAscending(res.sortedArray);
    } else {
        stubSort(res.sortedArray);
    }
    return res;
}

static std::string arrToString(const std::vector<double>& a) {
    std::string s = "[";
    for (size_t i = 0; i < a.size(); ++i) {
        if (i) s += ", ";
        s += std::to_string(static_cast<int>(a[i]));
    }
    return s + "]";
}

static bool approx(double a, double b) { return std::fabs(a - b) < 1e-9; }

int main(int argc, char* argv[]) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
#endif
    bool interactive = false;
    for (int i = 1; i < argc; ++i) {
        if (std::string(argv[i]) == "--interactive") interactive = true;
    }

    if (interactive) {
        int n;
        std::cout << "Введите n: ";
        if (!(std::cin >> n) || n <= 0) {
            std::cerr << "Некорректное n\n";
            return 2;
        }
        std::vector<double> a(n);
        std::cout << "Введите " << n << " элементов: ";
        for (int i = 0; i < n; ++i) std::cin >> a[i];
        PipelineResult r = runPipeline(a, true, true, true);
        std::cout << std::fixed << std::setprecision(2)
                  << "1) Сумма отрицательных = " << r.sum << "\n"
                  << "2) Произведение между max и min = " << r.product << "\n"
                  << "3) Массив по возрастанию: " << arrToString(r.sortedArray) << "\n";
        return 0;
    }

    // ---------------- Этап 1–4: нисходящее тестирование ----------------
    const std::vector<double> demo = {3.0, -2.0, 5.0, 4.0, -1.0, 6.0, 2.0};
    // Ожидается для реальных модулей: сумма = -3, произведение = -20,
    // отсортированный массив: [-2, -1, 2, 3, 4, 5, 6].
    const std::vector<double> demoSorted = {-2.0, -1.0, 2.0, 3.0, 4.0, 5.0, 6.0};
    const std::vector<std::string> stageNames = {
        "Этап 1: main + все заглушки (M1*, M2*, M3*)",
        "Этап 2: main + реальный M1 + заглушки M2*, M3*",
        "Этап 3: main + реальные M1, M2 + заглушка M3*",
        "Этап 4: все модули реальные (M1, M2, M3)"
    };
    const bool flags[4][3] = {
        {false, false, false},
        {true, false, false},
        {true, true, false},
        {true, true, true}
    };
    const double expSum[4] = {STUB_SUM, -3.0, -3.0, -3.0};
    const double expProd[4] = {STUB_PRODUCT, STUB_PRODUCT, -20.0, -20.0};
    const std::vector<double> expArr[4] = {demo, demo, demo, demoSorted};

    std::cout << "=== ЛР 6. Нисходящее тестирование (вход: " << arrToString(demo) << ") ===\n";
    std::cout << std::left << std::setw(52) << "Stage (module under test)"
              << std::setw(12) << "Sum" << std::setw(14) << "Product"
              << std::setw(28) << "Array" << "Check\n";
    int passed = 0, total = 0;
    for (int s = 0; s < 4; ++s) {
        PipelineResult r = runPipeline(demo, flags[s][0], flags[s][1], flags[s][2]);
        bool ok = approx(r.sum, expSum[s]) && approx(r.product, expProd[s]) &&
                  r.sortedArray.size() == expArr[s].size();
        for (size_t i = 0; ok && i < expArr[s].size(); ++i) {
            ok = approx(r.sortedArray[i], expArr[s][i]);
        }
        ++total;
        if (ok) ++passed;
        std::cout << std::left << std::setw(52) << stageNames[s]
                  << std::setw(12) << std::fixed << std::setprecision(2) << r.sum
                  << std::setw(14) << r.product
                  << std::setw(28) << arrToString(r.sortedArray)
                  << (ok ? "PASS" : "FAIL") << "\n";
    }

    // ---------------- Тесты реальных модулей ----------------
    struct TestCase {
        std::string name;
        std::vector<double> arr;
        double expSum;
        double expProd;
        std::vector<double> expSorted;
    };
    const std::vector<TestCase> tests = {
        {"T1", {3.0, -2.0, 5.0, 4.0, -1.0, 6.0, 2.0}, -3.0, -20.0, {-2.0, -1.0, 2.0, 3.0, 4.0, 5.0, 6.0}},
        {"T2", {1.0, 3.0, 2.0}, 0.0, 1.0, {1.0, 2.0, 3.0}},                 // min и max рядом
        {"T3", {-5.0}, -5.0, 1.0, {-5.0}},                                  // один элемент
        {"T4", {2.0, -2.0, 0.0, -2.0}, -4.0, 1.0, {-2.0, -2.0, 0.0, 2.0}}, // дубли min/max
        {"T5", {-1.0, 4.0, 3.0, -3.0, 2.0}, -4.0, 3.0, {-3.0, -1.0, 2.0, 3.0, 4.0}} // между min idx3 и max idx1 — элемент 3
    };
    std::cout << "\n=== Тесты реальных модулей (M1, M2, M3) ===\n";
    std::cout << std::left << std::setw(6) << "Test" << std::setw(30) << "Array"
              << std::setw(12) << "Sum" << std::setw(14) << "Product"
              << std::setw(28) << "Sorted" << "Check\n";
    for (const auto& t : tests) {
        PipelineResult r = runPipeline(t.arr, true, true, true);
        bool ok = approx(r.sum, t.expSum) && approx(r.product, t.expProd) &&
                  r.sortedArray.size() == t.expSorted.size();
        for (size_t i = 0; ok && i < t.expSorted.size(); ++i) {
            ok = approx(r.sortedArray[i], t.expSorted[i]);
        }
        ++total;
        if (ok) ++passed;
        std::cout << std::left << std::setw(6) << t.name << std::setw(30) << arrToString(t.arr)
                  << std::setw(12) << std::fixed << std::setprecision(2) << r.sum
                  << std::setw(14) << r.product
                  << std::setw(28) << arrToString(r.sortedArray)
                  << (ok ? "PASS" : "FAIL") << "\n";
    }
    std::cout << "\nИтог: пройдено " << passed << " из " << total << " проверок.\n";
    return (passed == total) ? 0 : 1;
}
