#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <set>
#include <map>
#include <unordered_map>
#include <algorithm>

using StringList = std::vector<std::string>;
using Char2D = std::vector<std::string>;
using Int2D = std::vector<std::vector<int>>;
using SetInt2 = std::set<std::pair<int, int>>;
using SetInt3 = std::set<std::tuple<int, int, int>>;

#define PRINT(message) do { std::cout << message << std::endl; } while(0)

// declares `<incr>` and `_size_<incr>` variables
#define LOOP(incr, _it1d) \
for (size_t incr = 0, _size_##incr = _it1d.size(); incr < _size_##incr; ++incr)

// declares `<incr_x>` `<incr_y>` `_width` and `_height` variables
#define LOOP2D(incr_y, incr_x, _it2d) \
for (size_t incr_y = 0, _height = _it2d.size(); incr_y < _height; ++incr_y) \
for (size_t incr_x = 0, _width = _it2d[0].size(); incr_x < _width; ++incr_x)

#define PAIR_UNPACK(a, b, pair) \
auto a = (pair).first; auto b = (pair).second;

#define TUPLE3_UNPACK(a, b, c, tuple) \
auto a = std::get<0>(tuple); auto b = std::get<1>(tuple); auto c = std::get<2>(tuple);

static StringList split(const std::string& line, const std::string& separators);
static void print_progress_bar(float progress_0_1);
void load_input_into(StringList& str_list);

size_t solve_part_1(const StringList& lines);
size_t solve_part_2(const StringList& lines);

int main()
{
    StringList lines;
    load_input_into(lines);
    
    size_t sol_1 = solve_part_1(lines);
    PRINT( "Answer part 1: " << sol_1 );

    size_t sol_2 = solve_part_2(lines);
    PRINT( "Answer part 2: " << sol_2 );

    return 0;
}

size_t solve_part_1(const StringList& lines)
{
    PRINT( "Running part 1..." );

    size_t cumul = 0;

    LOOP(i, lines);

    return cumul;
}


size_t solve_part_2(const StringList& lines)
{
    PRINT( "Running part 2..." );

    size_t cumul = 0;



    return cumul;
}






void print_progress_bar(float progress_0_1)
{
	static constexpr int bar_size = 40;
	static char progress_bar[(size_t)bar_size + 1];

	int bar_pos = (int)floor(progress_0_1 * (bar_size - 1));
	float bar_perc = 100.f * progress_0_1;

    memset(progress_bar, '=', bar_pos);
	progress_bar[bar_pos] = '>';
	progress_bar[bar_pos + 1] = '\0';

	printf("\r[%-*s] %.1f%%  ", bar_size, progress_bar, bar_perc);
}

StringList split(const std::string& line, const std::string& separators) 
{
    size_t pos = 0;
    StringList fields;
    while (pos != std::string::npos) 
    {
        size_t next = std::min(line.find_first_of(separators, pos), std::string::npos);
        std::string field = line.substr(pos, next - pos);
        pos = std::max(next, next + 1); // next + 1 oveflows to 0 if next == std::string::npos
        if (field.empty() == false) 
        {
            fields.push_back(field);
        }
    }
    return std::move(fields);
}

void load_input_into(StringList& str_list)
{
    std::cout << "Parsing input file..." << std::endl;
    std::ifstream file("input.txt", std::fstream::in);
    std::string line;
    while (!file.eof()) {        
        std::getline(file, line);
        str_list.push_back(line);
    }
}