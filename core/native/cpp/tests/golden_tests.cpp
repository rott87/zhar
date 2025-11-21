/**
 * Golden Tests за C++ Core
 * 
 * Тези тестове тестват golden файловете от examples/golden/ и examples/working/golden/
 * за да гарантират че C++ core парсва правилно всички примери.
 */

#include <gtest/gtest.h>
#include "../../frontend/parser/parser.h"
#include "../../frontend/lexer/token.h"
#include "../../frontend/ast/node.h"
#include <filesystem>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>

namespace fs = std::filesystem;
using namespace zhar::frontend;
namespace ast = ::zhar::frontend::ast;

class GoldenTests : public ::testing::Test {
protected:
    void SetUp() override {}
    
    std::vector<std::string> find_golden_files() {
        std::vector<std::string> golden_files;
        
        // Намираме project root (3 нива нагоре от core/native/cpp/tests/)
        fs::path test_dir = __FILE__;
        fs::path project_root = test_dir.parent_path().parent_path().parent_path().parent_path().parent_path();
        
        // Проверяваме examples/golden/
        fs::path examples_golden = project_root / "examples" / "golden";
        if (fs::exists(examples_golden) && fs::is_directory(examples_golden)) {
            for (const auto& entry : fs::directory_iterator(examples_golden)) {
                if (entry.is_regular_file() && entry.path().extension() == ".zhar") {
                    golden_files.push_back(entry.path().string());
                }
            }
        }
        
        // Проверяваме examples/working/golden/
        fs::path working_golden = project_root / "examples" / "working" / "golden";
        if (fs::exists(working_golden) && fs::is_directory(working_golden)) {
            for (const auto& entry : fs::directory_iterator(working_golden)) {
                if (entry.is_regular_file() && entry.path().extension() == ".zhar") {
                    golden_files.push_back(entry.path().string());
                }
            }
        }
        
        std::sort(golden_files.begin(), golden_files.end());
        return golden_files;
    }
    
    bool test_golden_file_parses(const std::string& golden_file) {
        // Прочитане на файла
        std::ifstream file(golden_file);
        if (!file.is_open()) {
            std::cerr << "Не може да се прочете файл: " << golden_file << std::endl;
            return false;
        }
        
        std::stringstream buffer;
        buffer << file.rdbuf();
        std::string source = buffer.str();
        file.close();
        
        // Tokenize
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) {
            std::cerr << "Tokenization грешки в " << golden_file << ":" << std::endl;
            auto errors = lexer.get_errors();
            for (const auto& error : errors) {
                std::cerr << "  " << error.message << std::endl;
            }
            return false;
        }
        
        // Parse
        Parser parser(tokens);
        auto program = parser.parse();
        
        if (parser.has_errors()) {
            std::cerr << "Parse грешки в " << golden_file << ":" << std::endl;
            auto errors = parser.get_errors();
            for (const auto& error : errors) {
                std::cerr << "  " << error.message << std::endl;
            }
            return false;
        }
        
        if (!program) {
            std::cerr << "Parse върна nullptr за " << golden_file << std::endl;
            return false;
        }
        
        std::cout << "✅ " << golden_file << " - парсира успешно" << std::endl;
        return true;
    }
};

TEST_F(GoldenTests, TestAllGoldenFilesParse) {
    auto golden_files = find_golden_files();
    
    ASSERT_FALSE(golden_files.empty()) << "Не са намерени golden файлове";
    
    std::cout << "Намерени " << golden_files.size() << " golden файла" << std::endl;
    
    int passed = 0;
    int failed = 0;
    std::vector<std::string> failed_files;
    
    for (const auto& golden_file : golden_files) {
        if (test_golden_file_parses(golden_file)) {
            passed++;
        } else {
            failed++;
            failed_files.push_back(golden_file);
        }
    }
    
    std::cout << "\nРезултати:" << std::endl;
    std::cout << "  Успешни: " << passed << std::endl;
    std::cout << "  Провалени: " << failed << std::endl;
    
    if (!failed_files.empty()) {
        std::cout << "\nГрешки:" << std::endl;
        for (const auto& file : failed_files) {
            std::cout << "  " << file << std::endl;
        }
    }
    
    EXPECT_EQ(failed, 0) << "Някои golden файлове не се парсват успешно";
}

TEST_F(GoldenTests, TestGoldenFilesCount) {
    auto golden_files = find_golden_files();
    size_t count = golden_files.size();
    
    std::cout << "Общо golden файлове: " << count << std::endl;
    
    // Очакваме поне 50 golden файла според документацията
    EXPECT_GE(count, 50) << "Очакваме поне 50 golden файла, намерени са " << count;
}

