"""
This was a nice one!

The problem involves constructing a password based on a seed and a series of steps.

I soon realized Part 1 was too easy and that the build pattern was leading to a quadratic grow of the password and
my spider senses told me that Part 2 was just going to be the same input but with a muuuuch bigger start point,
one that made it impossible to build the entire password for RAM limitations (I was right).

So since I was not competing for leaderboard, I quickly solved Part 1 with the trivial approach, but skipped
the submission of the answer, and focus directly on optimizing for the Part 2 I had imagined, so that I could
compete for least delta. I tried with a much bigger start position and indeed out-of-memory error it was.

So we need to find an approach that avoids building the entire password.

First thing I did was to print the build steps, modifying the input slightly to visualize the growth pattern.
I set start position at 165 and required a password length of 8.

abcde
^    v
abcdea
 ^^   vv
abcdeacb
  ^^^   vvv
abcdeacbedc
   ^^^^    vvvv
abcdeacbedccaed
    ^^^^^      vvvvv 
abcdeacbedccaedebcae
     ^^^^^^         vvvvvv
abcdeacbedccaedebcaecdebca
      ^^^^^^^             vvvvvvv
abcdeacbedccaedebcaecdebcaaccdebc
       ^^^^^^^^                  vvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb
        ^^^^^^^^^                        vvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde
         ^^^^^^^^^^                               vvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd
          ^^^^^^^^^^^                                       vvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc
           ^^^^^^^^^^^^                                                vvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeac
            ^^^^^^^^^^^^^                                                          vvvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeaccbedceacbedea
             ^^^^^^^^^^^^^^                                                                     vvvvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeaccbedceacbedeaaacbedceacbede
              ^^^^^^^^^^^^^^^                                                                                 vvvvvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeaccbedceacbedeaaacbedceacbedeccaacbedceacbed
               ^^^^^^^^^^^^^^^^                                                                                              vvvvvvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeaccbedceacbedeaaacbedceacbedeccaacbedceacbededccaacbedceacbe
                ^^^^^^^^^^^^^^^^^                                                                                                            vvvvvvvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeaccbedceacbedeaaacbedceacbedeccaacbedceacbededccaacbedceacbecbedccaacbedceacb
                 ^^^^^^^^^^^^^^^^^^                                                                                                                           vvvvvvvvvvvvvvvvvv
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeaccedceacbedeaccbedceacbedeaaacbedceacbedeccaacbedceacbededccaacbedceacbecbedccaacbedceacbedcbedccaacbedceac
|---------------------------------| <-- we need to build up to this point                                                  to get this password at position 165 --> |------| <-- size 8                                                                                

We can clearly see that the password length has a quadratic growth rate.
But the relevant part needed to build the last part of the password moves and grows linearly.
We can build up to that point, and knowing the relevant part we can flip it and we automatically know
the last part of the password, where the required password is.
And since the lenght of the final password length is small (I assumed 16 for the second part or not much
bigger since that was the answer to submit), we can be sure that for big starting position the entire
password will be contained in the final portion added to the string we need to build.

So we only need to build the string up to the required section that will be added at the end of the last step.
So we first compute how many steps are required to reach the start+length position via a dry loop.
In our case the start position is 165 and the password length is 8, so we need 18 building steps.

Once we know that, we can actually build the string up to position 2 * step:
abcdeacbedccaedebcaecdebcaaccdebcde
                 |----------------| <-- last step characters to reverse

Then we take the last step characters of the string and reverse it:
edcbedccaacbedceac

Then we take the difference from the start position and the length we reached with the dry loop, we have built a
string of size 176 to reach the position 165, so we take 8 characters starting from 165-176 = -11 from the end.
edcbedccaacbedceac
      |------| <-- password length
      |<---------- -11 from the end

And booooom, we have the password!


Note: This works here, but if the starting position would have been even bigger that the one considered here,
additional optimizations would be necessary to avoid constructing large portions of the password.
And I'm sure it can be done working directly with indices and folding them back to the original seed
with no need to construct the entire password, but this idea came to mind early and I didn't pursue it further.
"""

import sys

def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    seed = next(lines).split()[-1]
    start = int(next(lines).split()[-1])
    length = int(next(lines).split()[-1])

    sol_1 = solve_1(seed, start, length)
    
    start += 100000000000000
    sol_2 = solve_2(seed, start, length)
    
    print(f"Answer 1: {sol_1}")
    print(f"Answer 2: {sol_2}")


def solve_1(seed: str, start: int, length: int) -> str:
    """
    Trivial solution, directly constructing the password until the required length is reached.
    For the Part 2, the start position is waaaaaaay to big, to generate the password directly
    we would need more than 90 TB of RAM.
    """

    start = start - 1
    password = seed
    step = 0
    size = 1

    while len(password) < start + length:
        password += password[step:step+size][::-1]
        step += 1
        size += 1
        print(password)

    return password[start:start+length]



def pre_analysis(seed: str, start: int, length: int):
    """
    Pre-analysis to determine the final length, step, and size needed to reach the required start and length.
    This helps in avoiding the construction of the entire password for very large start positions.
    """
    step = 0
    size = 1
    final_length = len(seed)
    while final_length < start + length:
        final_length += size
        step += 1
        size += 1
    return final_length, step, size


def solve_2(seed: str, start: int, length: int) -> str:
    """
    Optimized solution for very large start positions, using pre-analysis to avoid constructing the entire password.
    The function first performs a pre-analysis to determine the final length, step, and size needed.
    Then it constructs only the necessary part of the password to extract the required segment.
    """

    f_length, f_step, f_size = pre_analysis(seed, start, length)

    start = start - 1
    password = seed
    step = 0
    size = 1

    while len(password) < (f_step + f_size):
        password += password[step:step+size][::-1]
        step += 1
        size += 1
        #print(password)

    neg_offset = start - f_length + 1

    relevant_part = password[f_step:f_step+f_size][::-1]

    #print()
    #print(f"Final length: {f_length}, Final step: {f_step}, Final size: {f_size}")
    #print(f"Start position: {start}")
    #print(f"Current password length: {len(password)}")
    #print("First part of the pass:\n" + password)
    #print("Needed part for the final password:\n" + password[f_step:f_step+f_size])
    #print("Last part of the pass:\n" + relevant_part)
    #print(f"Negative offset for relevant part: {neg_offset}")
    #print()
   
    return relevant_part[neg_offset:neg_offset+length]

if __name__ == "__main__":
    main()